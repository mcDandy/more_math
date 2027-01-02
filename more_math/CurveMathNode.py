import copy

import numpy as np
import torch

from comfy_api.input import CurveInput, LinearCurve, MonotoneCubicCurve
from comfy_api.latest import io

from .helper_functions import generate_dim_variables, set_f_variables, set_v_variables, get_metadata_variables, normalize_to_common_shape, parse_expr
from .ParseTree import MrmthParseTree
from .Parser.Func import FunctionValue, NativeFunction
from .Parser.UnifiedMathVisitor import UnifiedMathVisitor
from .Stack import MrmthStack


def _curve_function(name, curve):
    def sample(x):
        if isinstance(x, torch.Tensor):
            values = curve.interp_array(x.detach().cpu().numpy())
            return torch.as_tensor(values, dtype=torch.float64, device=x.device)
        if isinstance(x, FunctionValue):
            raise ValueError(f"{name} expects numeric sample positions, got {type(x).__name__}")
        xs = np.asarray(x, dtype=np.float64)
        if xs.ndim == 0:
            return curve.interp(float(xs))
        return torch.as_tensor(curve.interp_array(xs), dtype=torch.float64)

    return NativeFunction(1, sample)


def _zero_function(x):
    if isinstance(x, torch.Tensor):
        return torch.zeros_like(x)
    return 0.0


def _curve_metadata(curves):
    field_variables = {}
    for key, curve in curves.items():
        metadata = {
            "points": _curve_points(curve),
            "interpolation": _interpolation_name(curve),
        }
        field_variables.update(get_metadata_variables(key, metadata))
    return field_variables


def _curve_function_variables(curves, F, x, field_variables=None):
    variables = generate_dim_variables(x)
    variables.update({
        key: _curve_function(key, curve)
        for key, curve in curves.items()
    })
    if field_variables:
        variables.update(field_variables)

    zero = NativeFunction(1, _zero_function)
    aliases = ("a", "b", "c", "d")
    for index, alias in enumerate(aliases):
        variables[alias] = variables.get(f"V{index}", zero)

    curve_values = [variables[key] for key in curves]
    variables["V"] = curve_values
    variables["Vcnt"] = float(len(curve_values))
    variables["V_count"] = float(len(curve_values))

    set_f_variables(variables, F)
    variables.update({
        "w": variables.get("F0", 0.0),
        "x": variables.get("F1", 0.0),
        "y": variables.get("F2", 0.0),
        "z": variables.get("F3", 0.0),
        "X": x,
    })
    return variables


def _variables(V, F, x=None, field_variables=None):
    variables = dict(V) | generate_dim_variables(V["V0"])
    if field_variables:
        variables.update(field_variables)
    aliases = ("a", "b", "c", "d")
    zero = torch.zeros_like(V["V0"])
    for index, alias in enumerate(aliases):
        variables[alias] = V.get(f"V{index}", zero)

    set_v_variables(variables, V)
    set_f_variables(variables, F)
    variables.update({
        "w": variables.get("F0", 0.0),
        "x": variables.get("F1", 0.0),
        "y": variables.get("F2", 0.0),
        "z": variables.get("F3", 0.0),
    })

    if x is not None:
        variables["X"] = x
    return variables


def _visit_expression(expression, V, F, shape, stack, x=None, field_variables=None):
    tree = parse_expr(expression) if isinstance(expression, str) else expression
    variables = _variables(V, F, x, field_variables)
    return UnifiedMathVisitor(variables, shape, torch.device("cpu"), state_storage=stack).visit(tree)


def _curve_points(curve):
    return torch.tensor(curve.points, dtype=torch.float64).reshape(-1, 2)


INTERPOLATIONS = {LinearCurve: "linear", MonotoneCubicCurve: "monotone_cubic"}


def _interpolation_name(curve):
    # Curve math output and foreign CurveInput subclasses keep their own name; unknown types
    # fall back to the same default CurveInput.from_raw uses instead of rejecting the curve.
    return getattr(curve, "interpolation", None) or INTERPOLATIONS.get(type(curve), "monotone_cubic")


def _rebuild_curve(curve, points):
    return CurveInput.from_raw({"points": points.tolist(), "interpolation": _interpolation_name(curve)})


def _union_knots(curves):
    """Sorted control-point x positions with near-duplicates merged into a single knot."""
    knots = []
    for x in sorted({x for curve in curves.values() for x, _ in curve.points}):
        if not knots or abs(x - knots[-1]) > 1e-9 * max(1.0, abs(x)):
            knots.append(x)
    return np.asarray(knots, dtype=np.float64)


def _result_tensor(result, shape, name):
    result = torch.as_tensor(result, dtype=torch.float64, device="cpu")
    if result.ndim == 0:
        result = result.expand(shape)
    if tuple(result.shape) != tuple(shape):
        raise ValueError(f"{name} must return values shaped {tuple(shape)}, got {tuple(result.shape)}")
    return result


class CurveFunctionExecutor(CurveInput):
    """Curve whose values are produced by evaluating an expression over its input curves."""

    def __init__(self, curves, control_points, expression, F, stack, interpolation, field_variables=None):
        self.curves = curves
        self.control_points = control_points
        self.expression = expression
        self.F = F
        self.stack = stack
        self.interpolation = interpolation
        self.field_variables = _curve_metadata(curves) if field_variables is None else field_variables

    @property
    def points(self):
        if not self.control_points:
            return []
        xs = np.asarray([point[0] for point in self.control_points], dtype=np.float64)
        result = self._evaluate(xs)
        return list(zip(xs.tolist(), result.tolist()))

    def interp(self, x: float) -> float:
        return float(self.interp_array(np.asarray([x], dtype=np.float64))[0])

    def interp_array(self, xs: np.ndarray) -> np.ndarray:
        return self._evaluate(xs)

    def _evaluate(self, xs):
        xs = np.asarray(xs, dtype=np.float64)
        flat_xs = xs.reshape(-1)
        if flat_xs.size == 0:
            return np.empty_like(xs)

        x_tensor = torch.tensor(flat_xs, dtype=torch.float64, device="cpu")
        values = {
            name: torch.tensor(curve.interp_array(flat_xs), dtype=torch.float64, device="cpu")
            for name, curve in self.curves.items()
        }
        result = _visit_expression(
            self.expression,
            values,
            self.F,
            x_tensor.shape,
            self.stack,
            x_tensor,
            self.field_variables,
        )
        result = _result_tensor(result, x_tensor.shape, "Curve function expression").numpy()
        return result.reshape(xs.shape)


class CurveObjectMathExecutor(CurveFunctionExecutor):
    """Curve whose expression operates on its input curves as functions."""

    def _evaluate(self, xs):
        xs = np.asarray(xs, dtype=np.float64)
        flat_xs = xs.reshape(-1)
        if flat_xs.size == 0:
            return np.empty_like(xs)

        x_tensor = torch.tensor(flat_xs, dtype=torch.float64, device="cpu")
        tree = parse_expr(self.expression) if isinstance(self.expression, str) else self.expression
        visitor = UnifiedMathVisitor(
            _curve_function_variables(self.curves, self.F, x_tensor, self.field_variables),
            x_tensor.shape,
            torch.device("cpu"),
            state_storage=self.stack,
            allow_function_result=True,
        )
        result = visitor.visit(tree)
        if isinstance(result, FunctionValue):
            result = visitor.invoke_function(result, [x_tensor], tree)
        result = _result_tensor(result, x_tensor.shape, "Curve function expression").numpy()
        return result.reshape(xs.shape)


class CurveMathNode(io.ComfyNode):
    """
    Enables math expressions on Curves.

    In "decomposed" mode the expression works on the control-point arrays V0, V1, ...
    as [N, 2] tensors. In "function" mode the curves are exposed as samplable
    functions and the expression describes the resulting curve.
    """

    @classmethod
    def define_schema(cls) -> io.Schema:
        return io.Schema(
            node_id="mrmth_CurveMathNode",
            description="Enables math expressions on Curves, over control-point arrays or over the curves as functions.",
            display_name="Curve math",
            category="More math/math",
            inputs=[
                io.Autogrow.Input(
                    id="V",
                    template=io.Autogrow.TemplatePrefix(
                        io.Curve.Input("curve", socketless=False),
                        prefix="V",
                        min=1,
                        max=50,
                    ),
                ),
                io.Autogrow.Input(
                    id="F",
                    template=io.Autogrow.TemplatePrefix(
                        io.Float.Input("float", default=0.0, optional=True, force_input=True),
                        prefix="F",
                        min=1,
                        max=50,
                    ),
                ),
                io.DynamicCombo.Input("mode", options=[
                    io.DynamicCombo.Option("decomposed", [
                        io.MultiType.Input(
                            io.String.Input("points_expression", default="V0", multiline=False),
                            types=[io.String, MrmthParseTree],
                            tooltip="Expression applied to the control-point arrays V0, V1, ...; each is an [N, 2] tensor of [x, y] rows, so math on it moves x too. X is V0's x column.",
                        ),
                        io.MultiType.Input(
                            io.String.Input("function_expression", default="V0", multiline=False),
                            types=[io.String, MrmthParseTree],
                            tooltip="Expression applied to the evaluated curve values V0, V1, ... sampled at X. Lowercase x is the F1 input, uppercase X is the sample positions. Warning: it runs again on every sample, so avoid stateful functions like stack_push and stack_pop here.",
                        ),
                        io.Combo.Input(
                            id="length_mismatch",
                            options=["do nothing", "error", "tile", "pad", "interpolate"],
                            display_name="on size mismatch",
                            default="error",
                            tooltip="How to handle different control-point counts. Tile and pad treat the control points as plain [N, 2] tensors; interpolate resamples at the union of their control-point x positions.",
                        ),
                    ]),
                    io.DynamicCombo.Option("function", [
                        io.MultiType.Input(
                            io.String.Input("expression", default="V0", multiline=False),
                            types=[io.String, MrmthParseTree],
                            tooltip="Expression over V0, V1, ... as callable curve functions. Use V0(X) to sample a curve; function arithmetic is lifted pointwise. The output is sampled lazily at the union of input knots.",
                        ),
                    ]),
                ]),
                io.Boolean.Input(
                    id="remember_stack",
                    default=False,
                    display_name="Remember stack across batch",
                    tooltip="When the node runs multiple times in an execution, off gives every run a copy of the input stack so the runs do not affect each other, and on uses the input stack itself so each run starts from the stack the previous run produced.",
                ),
                MrmthStack.Input(id="stack", optional=True),
            ],
            outputs=[
                io.Curve.Output("curve"),
                MrmthStack.Output(),
            ],
        )

    @classmethod
    def execute(cls, V, F, mode, remember_stack=False, stack=None):
        work_stack = {} if stack is None else (stack if remember_stack else copy.deepcopy(stack))
        curves = {
            key: CurveInput.from_raw(curve)
            for key, curve in sorted(V.items(), key=lambda item: int(item[0][1:]))
            if curve is not None
        }
        if "V0" not in curves:
            raise ValueError("Curve math requires a connected V0 curve input")

        mode_name = mode["mode"]
        if mode_name == "function":
            knots = _union_knots(curves)
            control_points = [(float(x), 0.0) for x in knots]
            output_curve = CurveObjectMathExecutor(
                curves,
                control_points,
                mode["expression"],
                F,
                work_stack,
                _interpolation_name(curves["V0"]),
                _curve_metadata(curves),
            )
            return (output_curve, work_stack)
        if mode_name != "decomposed":
            raise ValueError(f"Unknown curve math mode: {mode_name!r}")

        points_expression = mode["points_expression"]
        function_expression = mode["function_expression"]
        length_mismatch = mode["length_mismatch"]
        points = {key: _curve_points(curve) for key, curve in curves.items()}
        initial_field_variables = _curve_metadata(curves)
        original_v0_points = points["V0"]
        if length_mismatch == "error":
            reference_count = points["V0"].shape[0]
            mismatches = [f"{key} has {value.shape[0]}" for key, value in points.items() if value.shape[0] != reference_count]
            if mismatches:
                raise ValueError(f"Curve control-point count mismatch: V0 has {reference_count}; {', '.join(mismatches)}")

        if length_mismatch == "interpolate":
            point_xs = _union_knots(curves)
            shared_xs = torch.as_tensor(point_xs, dtype=torch.float64, device="cpu")
            points = {}
            for key, curve in curves.items():
                point_ys = torch.as_tensor(curve.interp_array(point_xs), dtype=torch.float64, device="cpu")
                points[key] = torch.stack((shared_xs, point_ys.reshape(-1)), dim=1)
        else:
            point_keys = list(points)
            normalized_points = normalize_to_common_shape(*(points[key] for key in point_keys), mode=length_mismatch)
            points = dict(zip(point_keys, normalized_points))

        result = _visit_expression(
            points_expression,
            points,
            F,
            points["V0"].shape,
            work_stack,
            points["V0"][:, :1],
            initial_field_variables,
        )
        result = torch.as_tensor(result, dtype=torch.float64, device="cpu")
        if result.ndim != 2 or result.shape[1] != 2:
            raise ValueError(f"Control-points expression must return an [N, 2] tensor, got {tuple(result.shape)}")
        if not torch.equal(result, original_v0_points):
            curves["V0"] = _rebuild_curve(curves["V0"], result)

        output_curve = CurveFunctionExecutor(
            curves,
            result.tolist(),
            function_expression,
            F,
            work_stack,
            _interpolation_name(curves["V0"]),
            _curve_metadata(curves) if not torch.equal(result, original_v0_points) else initial_field_variables,
        )
        return (output_curve, work_stack)
