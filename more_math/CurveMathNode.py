import copy

import numpy as np
import torch

from comfy_api.input import CurveInput, LinearCurve, MonotoneCubicCurve
from comfy_api.latest import io

from .helper_functions import generate_dim_variables, get_f_variable, get_v_variable, normalize_to_common_shape, parse_expr
from .ParseTree import MrmthParseTree
from .Parser.UnifiedMathVisitor import UnifiedMathVisitor
from .Stack import MrmthStack


def _variables(V, F, x=None):
    variables = dict(V) | generate_dim_variables(V["V0"])
    aliases = ("a", "b", "c", "d")
    zero = torch.zeros_like(V["V0"])
    for index, alias in enumerate(aliases):
        variables[alias] = V.get(f"V{index}", zero)

    v_stacked, v_count = get_v_variable(V)
    variables["V"] = v_stacked
    variables["Vcnt"] = float(v_count)
    variables["V_count"] = float(v_count)

    f_values = {key: value if value is not None else 0.0 for key, value in F.items()}
    variables.update(f_values)
    variables.update({
        "w": f_values.get("F0", 0.0),
        "x": f_values.get("F1", 0.0),
        "y": f_values.get("F2", 0.0),
        "z": f_values.get("F3", 0.0),
    })
    f_stacked, f_count = get_f_variable(f_values)
    if f_stacked is not None:
        variables["F"] = f_stacked
    variables["Fcnt"] = float(f_count)
    variables["F_count"] = float(f_count)

    if x is not None:
        variables["X"] = x
    return variables


def _visit_expression(expression, V, F, shape, stack, x=None):
    tree = parse_expr(expression) if isinstance(expression, str) else expression
    variables = _variables(V, F, x)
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

    def __init__(self, curves, control_points, expression, F, stack, remember_stack, interpolation):
        self.curves = curves
        self.control_points = control_points
        self.expression = expression
        self.F = F
        self.stack = stack
        self.remember_stack = remember_stack
        self.interpolation = interpolation

    @property
    def points(self):
        if not self.control_points:
            return []
        xs = np.asarray([point[0] for point in self.control_points], dtype=np.float64)
        result = self._evaluate(xs, self._evaluation_stack())
        return list(zip(xs.tolist(), result.tolist()))

    def interp(self, x: float) -> float:
        return float(self.interp_array(np.asarray([x], dtype=np.float64))[0])

    def interp_array(self, xs: np.ndarray) -> np.ndarray:
        return self._evaluate(xs, self._evaluation_stack())

    def _evaluation_stack(self):
        return self.stack if self.remember_stack else copy.deepcopy(self.stack)

    def _evaluate(self, xs, stack):
        xs = np.asarray(xs, dtype=np.float64)
        flat_xs = xs.reshape(-1)
        if flat_xs.size == 0:
            return np.empty_like(xs)

        x_tensor = torch.tensor(flat_xs, dtype=torch.float64, device="cpu")
        values = {
            name: torch.tensor(curve.interp_array(flat_xs), dtype=torch.float64, device="cpu")
            for name, curve in self.curves.items()
        }
        result = _visit_expression(self.expression, values, self.F, x_tensor.shape, stack, x_tensor)
        result = _result_tensor(result, x_tensor.shape, "Curve function expression").numpy()
        return result.reshape(xs.shape)


class CurveMathNode(io.ComfyNode):
    @classmethod
    def define_schema(cls) -> io.Schema:
        return io.Schema(
            node_id="mrmth_CurveMathNode",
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
                io.MultiType.Input(
                    io.String.Input("points_expression", default="V0", multiline=False),
                    types=[io.String, MrmthParseTree],
                    tooltip="Expression applied to the control-point arrays V0, V1, ...; each is an [N, 2] tensor of [x, y] rows, so math on it moves x too. X is V0's x column. Use the size-mismatch dropdown to handle different point counts.",
                ),
                io.MultiType.Input(
                    io.String.Input("function_expression", default="V0", multiline=False),
                    types=[io.String, MrmthParseTree],
                    tooltip="Expression applied to the evaluated curve values V0, V1, ... sampled at X. Lowercase x is the F1 input, uppercase X is the sample positions.",
                ),
                io.Combo.Input(
                    id="length_mismatch",
                    options=["do nothing", "error", "tile", "pad", "interpolate"],
                    display_name="on size mismatch",
                    default="error",
                    tooltip="How to handle different control-point counts. Tile and pad treat the control points as plain [N, 2] tensors, so the x column is tiled or padded along with y; interpolate resamples every curve at the union of their control-point x positions.",
                ),
                io.Boolean.Input(
                    id="remember_stack",
                    default=False,
                    display_name="Remember stack across evaluation",
                    tooltip="Keep stack_push/stack_pop state between evaluations. Off reuses the input stack unchanged for the points script and for every sample of the function script; on lets both accumulate state into the returned stack.",
                ),
                MrmthStack.Input(id="stack", optional=True),
            ],
            outputs=[
                io.Curve.Output("curve"),
                MrmthStack.Output(),
            ],
        )

    @classmethod
    def execute(cls, V, F, points_expression, function_expression, remember_stack=False, stack=None, length_mismatch="error"):
        work_stack = {} if stack is None else (stack if remember_stack else copy.deepcopy(stack))
        curves = {
            key: CurveInput.from_raw(curve)
            for key, curve in sorted(V.items(), key=lambda item: int(item[0][1:]))
            if curve is not None
        }
        if "V0" not in curves:
            raise ValueError("Curve math requires a connected V0 curve input")

        points = {key: _curve_points(curve) for key, curve in curves.items()}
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

        result = _visit_expression(points_expression, points, F, points["V0"].shape, work_stack, points["V0"][:, :1])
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
            remember_stack,
            _interpolation_name(curves["V0"]),
        )
        returned_stack = work_stack if remember_stack else copy.deepcopy(work_stack)
        return (output_curve, returned_stack)
