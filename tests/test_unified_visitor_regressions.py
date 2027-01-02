import importlib
import math
import os

import numpy as np
import pytest
import torch
from PIL import ImageFont
from comfy_api.input import CurveInput, MonotoneCubicCurve

from more_math.CurveMathNode import CurveMathNode

from more_math.Parser.UnifiedMathVisitor import ChangeTrackingDict, MathDict, UnifiedMathVisitor
from more_math.helper_functions import checkLazyNew, parse_expr
from more_math.FloatMathNode import FloatMathNode
from more_math.ImageMathNode import ImageMathNode
from more_math.LatentMathNode import LatentMathNode
from more_math.MaskMathNode import MaskMathNode


def _visit(expression, variables):
    return UnifiedMathVisitor(variables).visit(parse_expr(expression))


def _curve_math(V, F, points_expression, function_expression, remember_stack=False, stack=None, length_mismatch="error"):
    mode = {
        "mode": "decomposed",
        "points_expression": points_expression,
        "function_expression": function_expression,
        "length_mismatch": length_mismatch,
    }
    return CurveMathNode.execute(V, F, mode, remember_stack=remember_stack, stack=stack)


def _curve_function_math(V, F, expression, remember_stack=False, stack=None):
    return CurveMathNode.execute(
        V,
        F,
        {"mode": "function", "expression": expression},
        remember_stack=remember_stack,
        stack=stack,
    )


def test_tracked_dict_arithmetic_preserves_original_baseline():
    values = {
        "changed": torch.tensor([1.0, 2.0]),
        "unchanged": torch.tensor([3.0, 4.0]),
    }
    result = _visit("V0 * 2", {"V0": ChangeTrackingDict(values)})

    assert isinstance(result, ChangeTrackingDict)
    assert result.get_changed_keys() == {"changed", "unchanged"}
    assert torch.equal(result._initial_values["changed"], values["changed"])
    assert torch.equal(result["changed"], torch.tensor([2.0, 4.0]))


def test_tracked_dict_mapping_uses_v0_baseline_and_untracked_v1():
    v0 = ChangeTrackingDict({"weight": torch.tensor([1.0, 2.0])})
    v1 = MathDict({"weight": torch.tensor([3.0, 4.0])})

    result = _visit("V0 + V1", {"V0": v0, "V1": v1})
    v1_result = _visit("V1", {"V0": v0, "V1": v1})

    assert result.get_changed_keys() == {"weight"}
    assert isinstance(v1_result, MathDict)
    assert not isinstance(v1_result, ChangeTrackingDict)


@pytest.mark.parametrize(
    "dtype_name",
    ("float8_e4m3fn", "float8_e4m3fnuz", "float8_e5m2", "float8_e5m2fnuz"),
)
def test_float8_operations_preserve_dtype(dtype_name):
    dtype = getattr(torch, dtype_name, None)
    if dtype is None:
        pytest.skip(f"{dtype_name} is unavailable in this PyTorch build")

    values = torch.tensor([1.0, 2.0], dtype=dtype)
    tensor_result = _visit("x * 2", {"x": values})
    unary_result = _visit("-x", {"x": values})
    math_result = _visit("log2(x)", {"x": values})
    hypot_result = _visit("hypot(3*x, 4*x)", {"x": values})
    logical_result = _visit("logical_and(x, 1)", {"x": values})
    dict_result = _visit("V0 * 2", {"V0": ChangeTrackingDict({"weight": values})})

    assert tensor_result.dtype == dtype
    assert unary_result.dtype == dtype
    assert math_result.dtype == dtype
    assert hypot_result.dtype == dtype
    assert logical_result.dtype == dtype
    assert dict_result["weight"].dtype == dtype
    assert torch.equal(tensor_result.float(), torch.tensor([2.0, 4.0]))
    assert torch.equal(unary_result.float(), torch.tensor([-1.0, -2.0]))
    assert torch.equal(math_result.float(), torch.tensor([0.0, 1.0]))
    assert torch.equal(hypot_result.float(), torch.tensor([5.0, 10.0]))
    assert torch.equal(logical_result.float(), torch.tensor([1.0, 1.0]))
    assert torch.equal(dict_result["weight"].float(), torch.tensor([2.0, 4.0]))


@pytest.mark.parametrize("call", ("f()", "f(1, 2)"))
def test_lambda_calls_require_exact_argument_count(call):
    with pytest.raises(ValueError, match="Lambda expects 1 arguments"):
        _visit(f"f = (x) -> x; {call}", {})


def test_lambda_arithmetic_and_unary_math_lift_to_functions():
    result = _visit("f = (x) -> x * 2; g = (x) -> x + 1; h = sin(f + g); h([0, 1])", {})

    assert result == pytest.approx([math.sin(1), math.sin(4)])
    result = _visit("f = (x) -> x * 2; g = 1 + f; g([0, 1])", {})
    assert result == [1, 3]


def test_lambda_functions_can_accept_and_return_functions():
    result = _visit(
        "compose = (f, g) -> (x) -> f(g(x)); "
        "f = (x) -> x * 2; g = (x) -> x + 1; "
        "h = compose(f, g); h([0, 1])",
        {},
    )

    assert result == [2, 4]


def test_any_expression_can_be_called():
    assert _visit("((t) -> t + 1)(3)", {}) == 4
    assert _visit("f = (x) -> x * 2; (f + f)(3)", {}) == 12
    assert _visit("fs = [(x) -> x + 10, (x) -> x + 20]; fs[1](0)", {}) == 20
    assert _visit("f = (x) -> (x) -> x * 3; f(2)(5)", {}) == 15


def test_named_functions_are_first_class_values():
    assert _visit(
        "plus(x, y) -> x + y; times(x, y) -> x * y; (plus * times * plus)(2, 3)",
        {},
    ) == 150
    assert _visit("increment(x) -> x + 1; apply(f, x) -> f(x); apply(increment, 2)", {}) == 3
    assert _visit("increment(x) -> x + 1; make() -> increment; f = make(); f(2)", {}) == 3
    assert _visit(
        "helper(x) -> x + 1; apply(x) -> helper(x); helper(x) -> x + 2; apply(1)",
        {},
    ) == 2


def test_named_functions_capture_variables_like_lambdas():
    lambda_expression = "offset = 1; f = (x) -> x + offset; offset = 2; f(0)"
    named_expression = "offset = 1; f(x) -> x + offset; offset = 2; f(0)"
    assert _visit(lambda_expression, {}) == _visit(named_expression, {}) == 1


def test_variable_bindings_shadow_named_functions():
    with pytest.raises(ValueError, match="f is not callable"):
        _visit("f(x) -> x; f = 1; f(2)", {})
    assert _visit("f = 1; f(x) -> x; f(2)", {}) == 2


def test_lambda_closes_over_named_functions_from_its_block():
    expression = (
        "make = () -> { helper(x) -> x + 1; return (y) -> helper(y); }; "
        "f = make(); helper(x) -> x + 10; f(2)"
    )
    assert _visit(expression, {}) == 3


def test_lambda_can_call_named_functions_defined_after_creation():
    expression = "f = (x) -> later(x); later(x) -> x + 1; f(2)"
    assert _visit(expression, {}) == 3


def test_calls_compose_with_indexing_and_operators():
    assert _visit("f = (x) -> [x, x + 1]; f(2)[1]", {}) == 3
    assert _visit("f = (x) -> [x, x + 1, x + 2]; f(1)[0:2]", {}) == [1, 2]
    assert _visit("f = (x) -> x + 1; f(2) ^ 2", {}) == 9
    assert _visit("f = (x) -> (x) -> (x) -> x + 1; f(1)(2)(3)", {}) == 4
    assert _visit("f = () -> (x) -> x * 5; f()(2)", {}) == 10
    assert _visit("fs = [(x) -> x * 2]; fs[0](fs[0](1))", {}) == 4


def test_functions_can_be_called_inside_control_flow():
    assert _visit("f = (x) -> x * 2; total = 0; for (i in [1, 2, 3]) total = total + f(i); total", {}) == 12
    assert _visit("f = (x) -> x; n = 0; while (f(n) < 3) n = n + 1; n", {}) == 3


@pytest.mark.parametrize("call", ("(1 + 2)(3)", "5(1)", "true(1)", '"text"(1)', "abs(-2)(1)"))
def test_computed_callee_must_be_callable(call):
    with pytest.raises(ValueError, match="is not callable"):
        _visit(call, {})


def test_function_arithmetic_rejects_mixed_arities_and_text():
    with pytest.raises(ValueError, match="same number of arguments"):
        _visit("f = (x) -> x; g = (x, y) -> x + y; f + g", {})

    with pytest.raises(ValueError, match="Cannot combine a function with text"):
        _visit('f = (x) -> x; f + "value"', {})


def test_combining_a_function_with_values_yields_a_function():
    assert _visit("f = (x) -> x * 2; (f + [1, 2])([10, 20])", {}) == [21, 42]
    assert _visit("f = (x) -> x * 2; ([10, 20] + f)([1, 2])", {}) == [12, 24]
    assert _visit("f = (x) -> x * 2; h = f + [[1, 2], [3, 4]]; h(1)", {}) == [[3, 4], [5, 6]]
    assert _visit("f = (x) -> x * 2; h = f + [1, 2]; sum(h([1, 2]))", {}) == pytest.approx(9.0)


class UnregisteredCurve(CurveInput):
    """Curve type that CurveInput.from_raw passes through unchanged and cannot rebuild."""

    def __init__(self, control_points):
        self._inner = MonotoneCubicCurve(control_points)

    @property
    def points(self):
        return self._inner.points

    def interp(self, x):
        return self._inner.interp(x)

    def interp_array(self, xs):
        return self._inner.interp_array(xs)


def test_curve_math_applies_function_expression_at_each_evaluation():
    curve = CurveInput.from_raw({"points": [(0.0, 0.0), (1.0, 1.0)], "interpolation": "linear"})
    result, _ = _curve_math({"V0": curve}, {"F0": 2.0}, "V0", "V0 * F0 + X")

    assert np.allclose(result.interp_array(np.array([0.0, 0.5, 1.0])), [0.0, 1.5, 3.0])
    assert result.points == [(0.0, 0.0), (1.0, 3.0)]


def test_curve_math_exposes_float_inputs_as_aliases_and_stacked_count():
    curve = CurveInput.from_raw({"points": [(0.0, 0.0), (1.0, 1.0)], "interpolation": "linear"})
    result, _ = _curve_math({"V0": curve}, {"F0": 2.0, "F1": 0.5}, "V0", "V0 * w + x + Fcnt")

    assert np.allclose(result.interp_array(np.array([0.0, 0.5, 1.0])), [2.5, 3.5, 4.5])

    result, _ = _curve_math({"V0": curve}, {"F0": None, "F1": None}, "V0", "w + x + y + z")

    assert np.allclose(result.interp_array(np.array([0.0, 0.5, 1.0])), [0.0, 0.0, 0.0])


def test_curve_math_combines_autogrowing_curve_inputs():
    first = CurveInput.from_raw({"points": [(0.0, 0.0), (1.0, 1.0)], "interpolation": "linear"})
    second = CurveInput.from_raw({"points": [(0.0, 1.0), (1.0, 0.0)], "interpolation": "linear"})
    result, _ = _curve_math({"V0": first, "V1": second}, {}, "V0", "V0 + V1")

    assert np.allclose(result.interp_array(np.array([0.0, 0.5, 1.0])), [1.0, 1.0, 1.0])


def test_curve_function_mode_operates_on_curves_as_functions():
    first = CurveInput.from_raw({"points": [(0.0, 0.0), (1.0, 1.0)], "interpolation": "linear"})
    second = CurveInput.from_raw({"points": [(0.0, 1.0), (1.0, 0.0)], "interpolation": "linear"})

    result, _ = _curve_function_math({"V0": first, "V1": second}, {}, "V0 + V1")
    assert np.allclose(result.interp_array(np.array([0.0, 0.5, 1.0])), [1.0, 1.0, 1.0])
    assert result.points == [(0.0, 1.0), (1.0, 1.0)]

    result, _ = _curve_function_math({"V0": first, "V1": second}, {}, "V0(V1(X))")
    assert np.allclose(result.interp_array(np.array([0.0, 0.5, 1.0])), [1.0, 0.5, 0.0])


def test_curve_function_mode_calls_computed_callees():
    curve = CurveInput.from_raw({"points": [(0.0, 0.0), (1.0, 1.0)], "interpolation": "linear"})

    result, _ = _curve_function_math({"V0": curve}, {}, "(V0 * 2)(X)")

    assert np.allclose(result.interp_array(np.array([0.0, 0.5, 1.0])), [0.0, 1.0, 2.0])

    result, _ = _curve_function_math({"V0": curve}, {}, "V[0](X)")

    assert np.allclose(result.interp_array(np.array([0.0, 0.5, 1.0])), [0.0, 0.5, 1.0])


def test_curve_function_mode_broadcasts_single_value_operands():
    curve = CurveInput.from_raw({"points": [(0.0, 0.0), (1.0, 1.0)], "interpolation": "linear"})

    result, _ = _curve_function_math({"V0": curve}, {}, "V0 + [1]")

    assert np.allclose(result.interp_array(np.array([0.0, 0.5, 1.0])), [1.0, 1.5, 2.0])


def test_curve_function_mode_curve_fulfils_the_curve_input_interface():
    curve = CurveInput.from_raw({"points": [(0.0, 0.0), (1.0, 1.0)], "interpolation": "linear"})

    result, _ = _curve_function_math({"V0": curve}, {}, "V0 * 2")

    assert result.interp(0.25) == 0.5
    assert np.allclose(result.to_lut(3), [0.0, 1.0, 2.0])
    assert result.interpolation == "linear"


def test_curve_function_mode_uses_zero_functions_for_missing_curves():
    curve = CurveInput.from_raw({"points": [(0.0, 0.0), (1.0, 1.0)], "interpolation": "linear"})

    result, _ = _curve_function_math({"V0": curve}, {}, "a(X) + b(X)")

    assert np.allclose(result.interp_array(np.array([0.0, 0.5, 1.0])), [0.0, 0.5, 1.0])


def test_curve_function_mode_reports_argument_count_errors():
    curve = CurveInput.from_raw({"points": [(0.0, 0.0), (1.0, 1.0)], "interpolation": "linear"})

    result, _ = _curve_function_math({"V0": curve}, {}, "(x, y) -> x + y")
    with pytest.raises(ValueError, match="Lambda expects 2 arguments"):
        result.interp_array(np.array([0.5]))

    result, _ = _curve_function_math({"V0": curve}, {}, "V0(1, 2)")
    with pytest.raises(ValueError, match="Function expects 1 arguments"):
        result.interp_array(np.array([0.5]))


def test_curve_function_mode_reports_non_numeric_sample_positions():
    curve = CurveInput.from_raw({"points": [(0.0, 0.0), (1.0, 1.0)], "interpolation": "linear"})

    result, _ = _curve_function_math({"V0": curve}, {}, "V0((t) -> t * 2)(X)")

    with pytest.raises(ValueError, match="V0 expects numeric sample positions, got LambdaFunction"):
        result.interp_array(np.array([0.5]))


def test_curve_function_mode_uses_union_knots_without_control_point_mismatch():
    first = CurveInput.from_raw({"points": [(0.0, 0.0), (0.5, 1.0), (1.0, 0.0)], "interpolation": "linear"})
    second = CurveInput.from_raw({"points": [(0.0, 1.0), (1.0, 1.0)], "interpolation": "linear"})

    result, _ = _curve_function_math({"V0": first, "V1": second}, {}, "V0 + V1")

    assert result.points == [(0.0, 1.0), (0.5, 2.0), (1.0, 1.0)]


def test_curve_math_schema_declares_two_conditional_modes():
    schema = CurveMathNode.define_schema()
    schema.validate()
    mode = next(input for input in schema.inputs if input.id == "mode")

    assert [option.key for option in mode.options] == ["decomposed", "function"]
    assert [input.id for input in mode.options[0].inputs] == [
        "points_expression",
        "function_expression",
        "length_mismatch",
    ]
    assert [input.id for input in mode.options[1].inputs] == ["expression"]


def test_curve_math_can_return_a_lambda_as_its_curve():
    curve = CurveInput.from_raw({"points": [(0.0, 0.0), (1.0, 1.0)], "interpolation": "linear"})

    result, _ = _curve_function_math({"V0": curve}, {}, "(t) -> sin(t)")

    assert np.allclose(result.interp_array(np.array([0.0, 0.5, 1.0])), [0.0, math.sin(0.5), math.sin(1.0)])


@pytest.mark.parametrize(
    ("length_mismatch", "expected_points"),
    [
        ("do nothing", [[0.0, 10.0], [1.0, 50.0]]),
        ("tile", [[0.0, 10.0], [1.0, 50.0], [0.0, 10.0]]),
        ("pad", [[0.0, 10.0], [1.0, 50.0], [0.0, 0.0]]),
        ("interpolate", [[0.0, 10.0], [0.5, 30.0], [1.0, 50.0]]),
    ],
)
def test_curve_math_handles_different_point_counts(length_mismatch, expected_points):
    first = CurveInput.from_raw({"points": [(0.0, 0.0), (0.5, 1.0), (1.0, 2.0)], "interpolation": "linear"})
    second = CurveInput.from_raw({"points": [(0.0, 10.0), (1.0, 50.0)], "interpolation": "linear"})
    result, _ = _curve_math(
        {"V0": first, "V1": second}, {}, "V1", "V0", length_mismatch=length_mismatch
    )

    assert result.control_points == expected_points


def test_curve_math_interpolation_uses_union_of_all_curve_knots():
    first = CurveInput.from_raw({"points": [(0.0, 0.0), (1.0, 10.0)], "interpolation": "linear"})
    second = CurveInput.from_raw({"points": [(0.25, 20.0), (0.75, 40.0)], "interpolation": "linear"})
    third = CurveInput.from_raw({"points": [(0.6, 60.0), (0.9, 90.0)], "interpolation": "linear"})
    result, _ = _curve_math(
        {"V0": first, "V1": second, "V2": third}, {}, "V1", "V0", length_mismatch="interpolate"
    )

    assert np.allclose(
        result.control_points,
        [
            [0.0, 20.0],
            [0.25, 20.0],
            [0.6, 34.0],
            [0.75, 40.0],
            [0.9, 40.0],
            [1.0, 40.0],
        ],
    )


def test_curve_math_errors_on_different_point_counts_by_default():
    first = CurveInput.from_raw({"points": [(0.0, 0.0), (1.0, 1.0)], "interpolation": "linear"})
    second = CurveInput.from_raw({"points": [(0.0, 1.0), (0.5, 0.5), (1.0, 0.0)], "interpolation": "linear"})

    with pytest.raises(ValueError, match="Curve control-point count mismatch"):
        _curve_math({"V0": first, "V1": second}, {}, "V0", "V0")


def test_curve_math_rebuilds_v0_after_size_mismatch_normalization():
    first = CurveInput.from_raw({"points": [(0.0, 0.0), (1.0, 1.0)], "interpolation": "linear"})
    second = CurveInput.from_raw({"points": [(0.0, 1.0), (0.5, 0.5), (1.0, 0.0)], "interpolation": "linear"})
    result, _ = _curve_math(
        {"V0": first, "V1": second}, {}, "V0", "V0", length_mismatch="pad"
    )

    assert len(result.control_points) == 3
    assert len(result.curves["V0"].points) == 3


def test_curve_math_edits_control_points_before_function_evaluation():
    curve = CurveInput.from_raw({"points": [(0.0, 0.0), (1.0, 1.0)], "interpolation": "linear"})
    result, _ = _curve_math(
        {"V0": curve},
        {},
        "transform_points(V0, [[1, 0, 0], [0, 2, 0], [0, 0, 1]])",
        "V0",
    )

    assert result.points == [(0.0, 0.0), (1.0, 2.0)]
    assert result.interp(0.5) == pytest.approx(1.0)


def test_curve_math_output_chains_into_another_curve_math_node():
    curve = CurveInput.from_raw({"points": [(0.0, 0.0), (1.0, 1.0)], "interpolation": "linear"})
    first, _ = _curve_math({"V0": curve}, {}, "V0 * 2", "V0")
    second, _ = _curve_math({"V0": first}, {}, "V0 * 3", "V0")

    assert second.points == [(0.0, 0.0), (6.0, 6.0)]
    assert np.allclose(second.interp_array(np.array([0.0, 3.0, 6.0])), [0.0, 3.0, 6.0])


def test_curve_math_rebuilds_unknown_curve_types():
    curve = UnregisteredCurve([(0.0, 0.0), (1.0, 1.0)])
    result, _ = _curve_math({"V0": curve}, {}, "V0 * 2", "V0")

    assert result.interpolation == "monotone_cubic"
    assert result.points == [(0.0, 0.0), (2.0, 2.0)]


def test_curve_math_points_expression_exposes_x_column():
    curve = CurveInput.from_raw({"points": [(0.0, 2.0), (1.0, 4.0)], "interpolation": "linear"})
    result, _ = _curve_math({"V0": curve}, {}, "V0 * (1 + X)", "V0")

    assert result.points == [(0.0, 2.0), (2.0, 8.0)]


def test_curve_math_stack_off_gives_every_node_run_the_input_stack():
    curve = CurveInput.from_raw({"points": [(0.0, 0.0), (1.0, 1.0)], "interpolation": "linear"})
    input_stack = {}

    first, first_stack = _curve_math({"V0": curve}, {}, "V0", "stack_push(0, V0); V0", stack=input_stack)
    first.interp_array(np.array([0.5]))

    assert input_stack == {}
    assert len(first_stack[0]) == 1

    second, _ = _curve_math({"V0": curve}, {}, "V0", "stack_has(0)", stack=input_stack)
    assert np.allclose(second.interp_array(np.array([0.5])), 0.0)


def test_curve_math_stack_on_gives_each_node_run_the_previous_runs_stack():
    curve = CurveInput.from_raw({"points": [(0.0, 0.0), (1.0, 1.0)], "interpolation": "linear"})
    input_stack = {}

    first, first_stack = _curve_math(
        {"V0": curve}, {}, "V0", "stack_push(0, V0); V0", remember_stack=True, stack=input_stack
    )
    first.interp_array(np.array([0.5]))

    assert first_stack is input_stack
    assert len(input_stack[0]) == 1

    second, _ = _curve_math({"V0": curve}, {}, "V0", "stack_has(0)", remember_stack=True, stack=input_stack)
    assert np.allclose(second.interp_array(np.array([0.5])), 1.0)


def test_curve_math_interpolate_merges_near_duplicate_knots():
    first = CurveInput.from_raw({"points": [(0.0, 0.0), (0.5, 5.0), (1.0, 10.0)], "interpolation": "linear"})
    second = CurveInput.from_raw({"points": [(0.0, 1.0), (0.5 + 1e-12, 2.0), (1.0, 3.0)], "interpolation": "linear"})
    result, _ = _curve_math(
        {"V0": first, "V1": second}, {}, "V0", "V0", length_mismatch="interpolate"
    )

    assert [x for x, _ in result.control_points] == [0.0, 0.5, 1.0]


def test_text_image_size_expression_is_evaluated_once(monkeypatch):
    visitor_module = importlib.import_module("more_math.Parser.UnifiedMathVisitor")
    default_font = ImageFont.load_default()
    monkeypatch.setattr(
        visitor_module.ImageFont,
        "truetype",
        lambda *args, **kwargs: default_font,
    )
    monkeypatch.setattr(visitor_module, "_is_allowed_font_file", lambda path: path == "mock-font")

    values = MathDict()
    _visit(
        'text_image("x", "mock-font", count(add_key(d, count(d), 1)))',
        {"d": values},
    )

    assert len(values) == 1


def test_text_image_rejects_font_path_outside_font_folders(monkeypatch):
    visitor_module = importlib.import_module("more_math.Parser.UnifiedMathVisitor")
    monkeypatch.setattr(visitor_module, "_find_font", lambda *args: None)
    path = os.path.abspath(__file__).replace("\\", "/")

    with pytest.raises(FileNotFoundError):
        _visit(f'text_image("x", "{path}", 12)', {})


def test_stack_list_of_tensors_with_negative_dimension():
    first = torch.tensor([1.0, 2.0])
    second = torch.tensor([3.0, 4.0])

    result = _visit("stack([a, b], -1)", {"a": first, "b": second})

    assert result.shape == (2, 2)
    assert torch.equal(result, torch.tensor([[1.0, 3.0], [2.0, 4.0]]))


def test_lambda_binds_loosest():
    assert _visit("f = (n) -> n <= 1 ? 1 : 2; f(0) + f(5)", {}) == 3.0
    assert _visit("f = (g, n) -> n <= 1 ? 1 : n * g(g, n - 1); f(f, 4)", {}) == 24.0
    assert _visit("h(p) -> p(3); h((x) -> x * 2)", {}) == 6.0
    assert _visit("c = 1; f = c ? (x) -> x + 1 : (x) -> x - 1; f(5)", {}) == 6.0
    assert _visit("f = (n) -> (n * 2); f(3)", {}) == 6.0
    assert _visit("a = 2; (a + 3) * (a)", {}) == 10.0


def test_script_has_to_end_with_a_value_not_a_lambda():
    with pytest.raises(ValueError, match="ends with a lambda"):
        _visit("(x) -> x * 2", {})
    with pytest.raises(ValueError, match="ends with a lambda"):
        _visit("f = (x) -> x * 2; f", {})
    assert _visit("f = (x) -> x * 2; f(V0)", {"V0": 3.0}) == 6.0
    assert _visit("V0 + V1", {"V0": 1.0, "V1": 2.0}) == 3.0


def test_stack_separate_tensors_followed_by_dimension():
    first = torch.tensor([1.0, 2.0])
    second = torch.tensor([3.0, 4.0])
    variables = {"a": first, "b": second}

    assert torch.equal(_visit("stack(a, b, 0)", variables), torch.stack([first, second]))
    assert torch.equal(_visit("stack(a, b, a, -1)", variables), torch.stack([first, second, first], dim=-1))
    assert torch.equal(_visit("stack(a, 0)", variables), first.unsqueeze(0))
    assert torch.equal(_visit("stack([a, b], 1)", variables), torch.stack([first, second], dim=1))


def test_stack_rejects_invalid_dimension_and_non_list_input():
    with pytest.raises(ValueError, match="stack expects a non-empty list"):
        _visit("stack(a)", {"a": torch.tensor([1.0, 2.0])})
    with pytest.raises(ValueError, match="stack dimension"):
        _visit("stack([a], 2)", {"a": torch.tensor([1.0, 2.0])})


@pytest.mark.parametrize("function", ("transpose", "swapaxes"))
def test_axis_swap_functions_support_negative_dimensions(function):
    values = torch.arange(24).reshape(2, 3, 4)

    result = _visit(f"{function}(x, -1, 0)", {"x": values})

    assert result.shape == (4, 3, 2)
    assert torch.equal(result, values.transpose(-1, 0))


def test_axis_swap_rejects_out_of_range_dimension():
    with pytest.raises(ValueError, match="transpose dimension"):
        _visit("transpose(x, 0, 2)", {"x": torch.ones(2, 3)})


def test_nonzero_returns_coordinate_indices():
    values = torch.tensor([[0.0, 2.0], [-1.0, 0.0]])

    result = _visit("nonzero(x)", {"x": values})

    assert result.dtype == torch.int64
    assert result.device == values.device
    assert torch.equal(result, torch.tensor([[0, 1], [1, 0]], dtype=torch.int64))


def test_nonzero_empty_result_preserves_rank():
    result = _visit("nonzero(x)", {"x": torch.zeros(2, 3)})

    assert result.shape == (0, 2)
    assert result.dtype == torch.int64


def test_unique_tensor_and_list():
    assert torch.equal(_visit("unique(x)", {"x": torch.tensor([3.0, 1.0, 2.0, 1.0])}), torch.tensor([1.0, 2.0, 3.0]))
    assert _visit("unique(x)", {"x": [3.0, 1.0, 3.0]}) == [1.0, 3.0]


@pytest.mark.parametrize(
    ("expression", "expected"),
    (("std(5)", 0.0), ("var(5)", 0.0), ("tnorm(-3)", -1.0), ("median(x)", 2.0)),
)
def test_scalar_and_list_statistics(expression, expected):
    assert _visit(expression, {"x": [4.0, 1.0, 3.0, 2.0]}) == expected


def test_gamma_tensor_keeps_sign_for_negative_inputs():
    result = _visit("gamma(x)", {"x": torch.tensor([-0.5, -1.5, 0.5])})

    assert torch.allclose(result, torch.tensor([math.gamma(-0.5), math.gamma(-1.5), math.gamma(0.5)]))


def test_get_value_out_of_bounds_reports_position():
    with pytest.raises(ValueError, match="1:0: Index 5 out of bounds"):
        _visit("get_value(x, [5])", {"x": torch.tensor([1.0, 2.0])})


def test_permute_accepts_negative_dims():
    assert _visit("permute(x, [0, -1, 1])", {"x": torch.zeros(2, 3, 4)}).shape == (2, 4, 3)


def test_blur_kernel_is_centred():
    image = torch.zeros(1, 1, 9, 9)
    image[0, 0, 4, 4] = 1.0

    result = _visit("blur(x, 1)", {"x": image})[0, 0]

    assert torch.allclose(result, result.flip(0)) and torch.allclose(result, result.flip(1))


def test_interpolate_zero_dim_tensor_is_scale_factor():
    assert _visit("interpolate_nearest(x, s)", {"x": torch.zeros(1, 1, 4, 4), "s": torch.tensor(2.0)}).shape == (1, 1, 8, 8)


def test_string_flip_and_concatenate():
    assert _visit('flip("abc", 0)', {}) == "cba"
    assert _visit('cat("a", "b", 0)', {}) == "ab"


def test_coords_uses_dtype_template():
    assert _visit("coords([2, 3], 1, t)", {"t": torch.zeros(1, dtype=torch.int64)}).dtype == torch.int64


def test_coords_is_axis_aligned_gradient():
    result = _visit("coordinates([2, 3], 1)", {})
    assert torch.equal(result, torch.tensor([[0.0, 1.0, 2.0], [0.0, 1.0, 2.0]]))


def test_gradient_extrapolates_and_applies_lambdas():
    result = _visit("gradient([3], [1], [2], (v) -> v + 1, (t) -> t * 2, none)", {})
    assert torch.equal(result, torch.tensor([-1.0, 1.0, 3.0]))


def test_gradient_curve_can_return_coordinates_for_generator():
    result = _visit("gradient([3], [0], [2], (p) -> p[0] + p[1], (t) -> [t, t * 2], none)", {})
    assert torch.equal(result, torch.tensor([0.0, 1.5, 3.0]))


def test_gradient_rotates_sampling_coordinates_about_midpoint():
    result = _visit("gradient([3, 3], [0, 0], [2, 0], none, none, [1.5707963267948966])", {})
    assert torch.allclose(result, torch.tensor([[0.5, 0.0, -0.5]]).expand(3, 3))


def test_gradient_short_rotation_list_selects_roll_planes():
    result = _visit("gradient([2, 2, 2], [0, 0, 0], [0, 1, 0], none, none, [1.5707963267948966])", {})
    expected = torch.tensor([[[0.5, -0.5], [0.5, -0.5]]] * 2)
    assert torch.allclose(result, expected)


def test_curve_generator_returns_unbounded_point_tensor():
    result = _visit("curve(3, [0], [2], (t) -> [2.5 + t, -0.5 - t])", {})
    assert result.shape == (3, 2)
    assert torch.equal(result, torch.tensor([[2.5, -0.5], [3.0, -1.0], [3.5, -1.5]]))


def test_curve_generator_uses_gradient_projection_and_optional_curve():
    result = _visit("curve(3, [0], [2])", {})
    assert result.shape == (3, 1)
    assert torch.equal(result, torch.tensor([[0.0], [0.5], [1.0]]))


def test_curve_generator_zero_samples_preserve_default_point_dimension():
    result = _visit("curve(0, [0], [2])", {})
    assert result.shape == (0, 1)


def test_curve_generator_rotates_sample_space_before_projection():
    result = _visit("curve(3, [0, 0], [2, 0], (t) -> [t], [1.5707963267948966])", {})
    assert torch.equal(result, torch.tensor([[0.5], [0.5], [0.5]]))


def test_bezier_evaluates_control_points_at_scalar_and_batched_parameters():
    controls = [[0, 0], [1, 2], [2, 0]]
    midpoint = _visit("bezier(controls, 0.5)", {"controls": controls})
    assert torch.equal(midpoint, torch.tensor([1.0, 1.0]))

    samples = _visit("bezier(controls, [0, 0.5, 1])", {"controls": controls})
    expected = torch.tensor([[0.0, 0.0], [1.0, 1.0], [2.0, 0.0]])
    assert torch.equal(samples, expected)


def test_bezier_supports_multidimensional_parameter_tensors_and_extrapolation():
    parameters = torch.tensor([[0.0, 0.5], [1.0, 1.5]])
    result = _visit("bezier(controls, t)", {"controls": [[0], [2]], "t": parameters})
    assert result.shape == (2, 2, 1)
    assert torch.equal(result[..., 0], parameters * 2)


def test_bezier_rejects_empty_or_non_point_control_data():
    with pytest.raises(ValueError, match="bezier points must have shape"):
        _visit("bezier([], 0.5)", {})


def test_halton_returns_low_discrepancy_points():
    result = _visit("halton(3, [4, 4])", {})
    expected = torch.tensor([[0.5, 1 / 3], [0.25, 2 / 3], [0.75, 1 / 9]])
    assert result.shape == (3, 2)
    assert torch.allclose(result, expected)


def test_halton_defaults_to_visitor_shape_rank():
    visitor = UnifiedMathVisitor({}, shape=(4, 5, 6))
    result = visitor.visit(parse_expr("halton(2)"))
    assert result.shape == (2, 3)


def test_halton_rejects_negative_count():
    with pytest.raises(ValueError, match="halton count must be nonnegative"):
        _visit("halton(-1)", {})


def test_grid_points_returns_row_major_coordinates():
    result = _visit("grid_points([2, 3])", {})
    expected = torch.tensor([[0, 0], [0, 1], [0, 2], [1, 0], [1, 1], [1, 2]], dtype=torch.float32)
    assert torch.equal(result, expected)


def test_transform_points_uses_homogeneous_matrix_convention():
    result = _visit("transform_points([[1, 0]], [[0, -1, 2], [1, 0, 3], [0, 0, 1]])", {})
    assert torch.equal(result, torch.tensor([[2.0, 4.0]]))


def test_rasterize_points_sums_collisions_and_ignores_outside_points():
    result = _visit("rasterize_points([[0.2, 0.2], [0.4, 0.4], [1, 1], [2, 0]], [2, 2], [2, 3, 5, 7])", {})
    assert torch.equal(result, torch.tensor([[5.0, 0.0], [0.0, 5.0]]))


def test_curve_distance_uses_nearest_point_on_segments_not_vertices():
    result = _visit("curve_distance([[0, 0], [2, 0]], [3, 2])", {})
    expected = torch.tensor([[0.0, 1.0], [0.0, 1.0], [0.0, 1.0]])
    assert torch.equal(result, expected)


def test_curve_vector_points_toward_nearest_polyline_point():
    result = _visit("curve_vector([[0, 0], [2, 0]], [3, 2])", {})
    expected = torch.tensor([
        [[0.0, 0.0], [0.0, -1.0]],
        [[0.0, 0.0], [0.0, -1.0]],
        [[0.0, 0.0], [0.0, -1.0]],
    ])
    assert torch.equal(result, expected)


def test_curve_distance_handles_single_and_repeated_points():
    result = _visit("curve_distance([[2, 1], [2, 1]], [3, 2])", {})
    assert torch.equal(result, torch.tensor([[math.sqrt(5), 2.0], [math.sqrt(2), 1.0], [1.0, 0.0]]))


def test_curve_fields_chunk_segments_and_accept_empty_output_shapes():
    points = [[index, 0] for index in range(301)]
    result = _visit("curve_distance(points, [1, 2])", {"points": points})
    assert torch.equal(result, torch.tensor([[0.0, 1.0]]))
    empty = _visit("curve_vector(points, [0, 2])", {"points": points})
    assert empty.shape == (0, 2, 2)


def test_curve_fields_require_nonempty_real_points_and_matching_dimensions():
    with pytest.raises(ValueError, match="curve_distance points must have shape"):
        _visit("curve_distance([], [2, 2])", {})
    with pytest.raises(ValueError, match="curve_vector points must have shape"):
        _visit("curve_vector([[0]], [2, 2])", {})
    with pytest.raises(ValueError, match="curve_distance shape must have at least one dimension"):
        _visit("curve_distance([[0, 0]], [])", {})
    with pytest.raises(ValueError, match="curve_vector dimensions must be nonnegative"):
        _visit("curve_vector([[0, 0]], [-1, 2])", {})
    with pytest.raises(ValueError, match="curve_distance points must be real-valued"):
        _visit("curve_distance(points, [2, 2])", {"points": torch.zeros(2, 2, dtype=torch.complex64)})


def test_curve_field_smooth_rounds_polyline_corners():
    points = [[0, 0], [6, 0], [6, 6]]
    linear = _visit("curve_distance(points, [7, 7])", {"points": points})
    assert torch.equal(linear, _visit("curve_distance(points, [7, 7], 0)", {"points": points}))

    smoothed = _visit("curve_distance(points, [7, 7], 1)", {"points": points})
    assert not torch.equal(smoothed, linear)
    assert smoothed[4, 1] > linear[4, 1]

    vectors = _visit("curve_vector(points, [7, 7], 0.6)", {"points": points})
    distances = _visit("curve_distance(points, [7, 7], 0.6)", {"points": points})
    assert torch.allclose(vectors.norm(dim=-1), distances, atol=1e-4)


def test_curve_field_smooth_needs_three_points_and_stays_in_range():
    corner = [[0, 0], [3, 0], [6, 3]]
    straight = [[0, 0], [6, 0]]
    assert torch.equal(
        _visit("curve_distance(points, [7, 2], 1)", {"points": straight}),
        _visit("curve_distance(points, [7, 2])", {"points": straight}),
    )
    duplicates = [[2, 3], [2, 3], [2, 3]]
    assert torch.equal(
        _visit("curve_distance(points, [7, 2], 1)", {"points": duplicates}),
        _visit("curve_distance(points, [7, 2])", {"points": duplicates}),
    )

    with pytest.raises(ValueError, match="curve_distance smooth must be between 0 and 1"):
        _visit("curve_distance(points, [7, 2], 1.5)", {"points": corner})
    with pytest.raises(ValueError, match="curve_vector smooth must be a scalar"):
        _visit("curve_vector(points, [7, 2], t)", {"points": corner, "t": torch.tensor([0.5, 0.5])})
    with pytest.raises(ValueError, match="curve_distance smooth must be a number"):
        _visit('curve_distance(points, [7, 2], "x")', {"points": corner})
    with pytest.raises(ValueError, match="curve_distance max_samples expects scalar dimensions"):
        _visit("curve_distance(points, [7, 2], 1, [16, 8])", {"points": corner})


def test_curve_tangent_follows_the_nearest_segment():
    straight = _visit("curve_tangent([[0, 0], [2, 0]], [3, 2])", {})
    assert straight.shape == (3, 2, 2)
    assert torch.equal(straight, torch.tensor([[[1.0, 0.0], [1.0, 0.0]]] * 3))

    corner = [[0, 0], [4, 0], [4, 4]]
    tangent = _visit("curve_tangent(corner, [5, 5])", {"corner": corner})
    assert torch.equal(tangent[4, 3], torch.tensor([0.0, 1.0]))
    assert torch.equal(tangent[1, 2], torch.tensor([1.0, 0.0]))
    assert torch.equal(_visit("curve_tangent([[1, 1]], [2, 2])", {}), torch.zeros(2, 2, 2))


def test_curve_field_smoothing_resolves_the_spline_at_grid_spacing():
    # the smoothed polyline feeds the nearest-point search, so facets wider than a cell band the fields
    points = "[[-60, 32], [120, -40], [40, 120], [-80, 32]]"
    reference = _visit(f"curve_tangent(catmull_rom({points}, linspace(0, 1, 4001)), [64, 64], 0)", {})
    smoothed = _visit(f"curve_tangent({points}, [64, 64], 1)", {})
    coarse = _visit(f"curve_tangent(catmull_rom({points}, linspace(0, 1, 193)), [64, 64], 0)", {})

    def max_angle_error(field):
        return torch.acos((field * reference).sum(-1).clamp(-1, 1)).rad2deg().max().item()

    assert max_angle_error(smoothed) < max_angle_error(coarse) / 2


def test_curve_field_max_samples_caps_the_smoothing_density():
    points = "[[-60, 32], [120, -40], [40, 120], [-80, 32]]"
    reference = _visit(f"curve_tangent(catmull_rom({points}, linspace(0, 1, 4001)), [64, 64], 0)", {})

    def max_angle_error(field):
        return torch.acos((field * reference).sum(-1).clamp(-1, 1)).rad2deg().max().item()

    capped = _visit(f"curve_tangent({points}, [64, 64], 1, 32)", {})
    assert max_angle_error(capped) > max_angle_error(_visit(f"curve_tangent({points}, [64, 64], 1)", {}))
    assert torch.equal(
        _visit(f"curve_tangent({points}, [64, 64], 1, 0)", {}),
        _visit(f"curve_tangent({points}, [64, 64], 1)", {}),
    )


def test_curve_parameter_measures_position_along_the_curve():
    parameter = _visit("curve_parameter([[0, 0], [10, 0]], [3, 11])", {})
    assert torch.equal(parameter[0], torch.zeros(11))
    assert torch.allclose(parameter[1], torch.full((11,), 0.1), atol=1e-5)


def test_curve_normal_is_the_tangent_turned_a_quarter_turn():
    tangent = _visit("curve_tangent([[0, 0], [0, 10]], [7, 7])", {})
    normal = _visit("curve_normal([[0, 0], [0, 10]], [7, 7])", {})
    assert torch.equal(normal[..., 0], -tangent[..., 1])
    assert torch.equal(normal[..., 1], tangent[..., 0])
    with pytest.raises(ValueError, match="curve_normal needs a rank-2 shape"):
        _visit("curve_normal([[0, 0, 0], [1, 0, 0]], [3, 3, 3])", {})


def test_curve_length_measures_the_polyline_arc_length():
    assert _visit("curve_length([[0, 0], [6, 0], [6, 6]])", {}).item() == 12.0
    assert _visit("curve_length([[2, 3]])", {}).item() == 0.0
    assert not torch.equal(
        _visit("curve_length([[0, 0], [6, 0], [6, 6]], 1)", {}),
        _visit("curve_length([[0, 0], [6, 0], [6, 6]])", {}),
    )


def test_catmull_rom_closed_wraps_through_the_closing_segment():
    square = [[2, 2], [10, 2], [10, 10], [2, 10]]
    corners = _visit("catmull_rom(square, [0, 0.25, 0.5, 0.75], 1)", {"square": square})
    assert torch.allclose(corners, torch.tensor(square, dtype=torch.float32), atol=1e-4)

    start = _visit("catmull_rom(square, 0, 1)", {"square": square})
    assert torch.allclose(_visit("catmull_rom(square, 1, 1)", {"square": square}), start, atol=1e-4)
    assert torch.allclose(_visit("catmull_rom(square, 2, 1)", {"square": square}), start, atol=1e-4)
    assert not torch.allclose(_visit("catmull_rom(square, 1)", {"square": square}), start)


def test_resample_curve_closed_closes_the_path():
    square = [[2, 2], [10, 2], [10, 10], [2, 10]]
    ring = _visit("resample_curve(square, 40, 1, 0, 1)", {"square": square})
    assert torch.allclose(ring[0], ring[-1], atol=1e-4)
    assert torch.linalg.vector_norm(ring - torch.tensor([10.0, 10.0]), dim=1).min() < 0.5

    open_path = _visit("resample_curve(square, 40, 1)", {"square": square})
    assert not torch.allclose(open_path[0], open_path[-1], atol=1e-4)


def test_degenerate_closed_curve_ops_handle_single_point_paths():
    resampled = _visit("resample_curve([[1, 2]], 3, 0, 0, true)", {})
    assert torch.equal(resampled, torch.tensor([[1.0, 2.0]] * 3))

    points = [[1, 1], [1, 1], [1, 1]]
    smooth = _visit("polygon_distance(points, [3, 3], 1)", {"points": points})
    straight = _visit("polygon_distance(points, [3, 3])", {"points": points})
    assert torch.equal(smooth, straight)


def test_interp_extrapolation_extends_the_end_segments():
    values = {"x": torch.tensor([-1.0, 3.0])}
    assert torch.equal(_visit("interp(x, [0, 1], [0, 10])", values), torch.tensor([0.0, 10.0]))
    assert torch.equal(_visit('interp(x, [0, 1], [0, 10], "linear", "linear")', values), torch.tensor([-10.0, 30.0]))
    assert torch.equal(_visit('interp(x, [0, 1, 2], [0, 10, 15], "linear", "linear")', values), torch.tensor([-10.0, 20.0]))
    with pytest.raises(ValueError, match="interp extrapolation must be clamp or linear"):
        _visit('interp(0.5, [0, 1], [0, 10], "linear", "wrap")', {})


def test_interp_closed_loops_by_the_key_period():
    values = {"x": torch.tensor([-30.0, -6.0, 0.0, 24.0, 30.0])}
    looped = _visit('interp(x, [0, 12, 24], [0.2, 1.0, 0.5], "linear", "clamp", 1)', values)
    assert torch.allclose(looped, torch.tensor([0.75, 0.75, 0.2, 0.2, 0.6]), atol=1e-6)
    assert _visit('interp(30, [0, 12, 24], [0.2, 1.0, 0.5], "step", "clamp", 1)', {}) == 0.2
    assert _visit('interp(30, [5], [7.0], "linear", "clamp", 1)', {}) == 7.0


def test_rasterize_points_mode_combines_duplicate_cells():
    points = {"points": [[2, 3], [2, 3], [0, 0]], "values": [2.0, 5.0, -4.0]}
    for mode, expected in (("sum", 7.0), ("max", 5.0), ("min", 2.0)):
        field = _visit(f'rasterize_points(points, [5, 5], values, "{mode}")', points)
        assert field[2, 3].item() == expected
        assert field[0, 0].item() == -4.0
        assert field[4, 4].item() == 0.0
    with pytest.raises(ValueError, match="rasterize_points mode must be sum, max or min"):
        _visit('rasterize_points(points, [5, 5], values, "average")', points)


def test_polygon_distance_is_negative_inside_and_winding_independent():
    square = [[2, 2], [10, 2], [10, 10], [2, 10]]
    field = _visit("polygon_distance(square, [13, 13])", {"square": square})
    assert field[6, 6] == -4.0
    assert torch.allclose(field[12, 12], torch.tensor(2.0 * math.sqrt(2)))
    assert torch.equal(field, _visit("polygon_distance(square, [13, 13])", {"square": square[::-1]}))

    concave = [[2, 2], [10, 2], [10, 6], [6, 6], [6, 10], [2, 10]]
    notch = _visit("polygon_distance(c, [13, 13])", {"c": concave})
    assert notch[9, 9] > 0
    assert notch[3, 9] < 0


def test_polygon_distance_smooth_rounds_the_polygon():
    square = [[2, 2], [10, 2], [10, 10], [2, 10]]
    straight = _visit("polygon_distance(square, [13, 13])", {"square": square})
    smoothed = _visit("polygon_distance(square, [13, 13], 1)", {"square": square})
    assert not torch.equal(smoothed, straight)
    # the cyclic spline bulges past the edge midpoints, and the closing side stays in the path
    assert smoothed.min() < straight.min()
    assert torch.allclose(smoothed[1, 1], smoothed[11, 11], atol=1e-4)


def test_polygon_distance_needs_a_plane():
    with pytest.raises(ValueError, match="polygon_distance needs a rank-2 shape"):
        _visit("polygon_distance([[0, 0, 0], [1, 0, 0]], [4, 4, 4])", {})


def test_curve_nearest_returns_points_on_the_polyline():
    result = _visit("curve_nearest([[0, 0], [2, 0]], q)", {"q": [[1, 1], [5, 3], [-3, 2]]})
    assert torch.equal(result, torch.tensor([[1.0, 0.0], [2.0, 0.0], [0.0, 0.0]]))

    path = [[0, 0], [4, 0], [4, 4]]
    queries = torch.stack((torch.arange(9).repeat_interleave(7), torch.arange(7).repeat(9)), dim=1).float()
    nearest = _visit("curve_nearest(p, q)", {"p": path, "q": queries})
    distance = torch.linalg.vector_norm(nearest - queries, dim=1).reshape(9, 7)
    assert torch.allclose(distance, _visit("curve_distance(p, [9, 7])", {"p": path}), atol=1e-4)


def test_curve_nearest_rejects_mismatched_or_complex_queries():
    with pytest.raises(ValueError, match="curve_nearest points must have shape"):
        _visit("curve_nearest([[0, 0]], q)", {"q": [[0, 0, 0]]})
    with pytest.raises(ValueError, match="curve_nearest query must be a real"):
        _visit("curve_nearest([[0, 0]], q)", {"q": torch.zeros(2, 2, dtype=torch.complex64)})


def test_catmull_rom_interpolates_its_points():
    result = _visit("catmull_rom([[0, 0], [1, 2], [2, 0]], [0, 0.5, 1])", {})
    assert torch.equal(result, torch.tensor([[0.0, 0.0], [1.0, 2.0], [2.0, 0.0]]))

    batched = _visit("catmull_rom(p, t)", {"p": [[0, 0], [1, 2], [2, 0]], "t": torch.tensor([[0.1, 0.4], [0.7, 1.0]])})
    assert batched.shape == (2, 2, 2)
    assert torch.allclose(_visit("catmull_rom([[0, 0], [1, 2], [2, 0]], -0.5)", {}), torch.tensor([-1.0, 2.0]), atol=1e-4)

    with pytest.raises(ValueError, match="catmull_rom points must have shape"):
        _visit("catmull_rom([[0, 0]], 0.5)", {})


def test_catmull_rom_follows_the_spline_resample_curve_smooths_to():
    path = [[0, 0], [4, 1], [6, 5], [2, 7], [-1, 4]]
    samples = _visit("catmull_rom(p, linspace(0, 1, 200))", {"p": path})
    dense = _visit("resample_curve(p, 4000, 1)", {"p": path})
    gap = torch.linalg.vector_norm(samples.unsqueeze(1) - dense.unsqueeze(0), dim=-1).min(dim=1).values
    assert gap.max() < 0.01


def test_resample_curve_uses_linear_arc_length_by_default():
    result = _visit("resample_curve([[0, 0], [1, 0], [1, 3]], 5)", {})
    expected = torch.tensor([[0, 0], [1, 0], [1, 1], [1, 2], [1, 3]], dtype=torch.float32)
    assert torch.equal(result, expected)


def test_resample_curve_smooths_path_and_preserves_endpoints():
    points = [[0, 0], [1, 0], [1, 1]]
    linear = _visit("resample_curve(points, 9)", {"points": points})
    smooth = _visit("resample_curve(points, 9, 1)", {"points": points})
    assert smooth.shape == (9, 2)
    assert torch.equal(smooth[0], torch.tensor([0.0, 0.0]))
    assert torch.equal(smooth[-1], torch.tensor([1.0, 1.0]))
    assert not torch.allclose(smooth, linear)


def test_resample_curve_smoothing_honours_the_requested_point_count():
    resampled = _visit("resample_curve([[0, 0], [64, 8], [128, 0]], 1200, 1)", {})
    steps = resampled[1:] - resampled[:-1]
    steps = steps / steps.norm(dim=-1, keepdim=True)
    assert torch.unique(steps.round(decimals=3), dim=0).shape[0] > 250


def test_resample_curve_max_samples_caps_the_smoothed_density():
    def step_directions(expression):
        points = _visit(expression, {})
        steps = points[1:] - points[:-1]
        steps = steps / steps.norm(dim=-1, keepdim=True)
        return torch.unique(steps.round(decimals=3), dim=0).shape[0]

    path = "[[0, 0], [64, 8], [128, 0]]"
    assert step_directions(f"resample_curve({path}, 1200, 1, 64)") < 100
    assert step_directions(f"resample_curve({path}, 1200, 1)") > 250


def test_resample_curve_handles_duplicate_points():
    result = _visit("resample_curve([[2, 3], [2, 3], [2, 3]], 4, 1)", {})
    assert torch.equal(result, torch.tensor([[2.0, 3.0]] * 4))


def test_resample_curve_empty_input_can_produce_empty_float_output():
    result = _visit("resample_curve(points, 0)", {"points": torch.empty((0, 2), dtype=torch.int64)})
    assert result.shape == (0, 2)
    assert result.dtype == torch.float32


@pytest.mark.parametrize(
    "expression",
    (
        "perlin(1, 8, 1, 0, [256, 256])",
        "perlin(1, 8, 4, 0, [16, 16, 16])",
        "plasma(1, 8, 1, 0, [256, 256])",
        "ridged(1, 8, 1, 0, [256, 256])",
        "domain_warp(1, 8, 4, 4, 4, 2, 0, [256, 256])",
        "cellular(1, 8, 1, 0, [256, 256])",
    ),
)
def test_procedural_noise_stays_in_unit_range(expression):
    result = _visit(expression, {})

    assert result.min() >= 0.0 and result.max() <= 1.0


@pytest.mark.parametrize("octaves", (0, -1))
def test_plasma_nonpositive_octaves_stays_finite(octaves):
    result = _visit(f"plasma(1, 8, {octaves}, 0, [8])", {})

    assert torch.isfinite(result).all()
    assert result.min() >= 0.0 and result.max() <= 1.0


def test_perlin_uses_full_unit_range():
    result = _visit("perlin(1, 8, 1, 0, [4096])", {})

    assert result.min() < 0.05 and result.max() > 0.95


def test_indexed_assignment_does_not_modify_input_tensor():
    a = torch.zeros(3)
    result = _visit("a[0] = 5; a[1] = 6; a", {"a": a})

    assert torch.equal(a, torch.zeros(3))
    assert torch.equal(result, torch.tensor([5.0, 6.0, 0.0]))


def test_user_function_named_like_builtin_visitor():
    assert _visit("sigmoid(x) -> x + 1; sigmoid(1)", {}) == 2


@pytest.mark.parametrize("expression, needed", [
    ("w += 1; w", True),
    ("f() -> w * 2; f()", True),
    ("f(w) -> w * 2; f(1)", False),
])
def test_lazy_check_finds_hidden_reads(expression, needed):
    assert ("F0" in checkLazyNew(expression, {"V0": 1.0}, {"F0": None})) == needed


@pytest.mark.parametrize("expression, expected", [
    ("w", {"F.F0"}),
    ("F1", {"F.F1"}),
    ("F", {"F.F0", "F.F1"}),
])
def test_lazy_check_returns_original_autogrow_input_keys(expression, expected):
    floats = {
        "F0": (None, "F.F0"),
        "F1": (None, "F.F1"),
    }

    assert checkLazyNew(expression, {}, floats, original_input_keys=True) == expected


def test_lazy_check_accepts_empty_autogrow_group():
    assert checkLazyNew("F", {}, ({}, "F"), original_input_keys=True) == set()
    assert checkLazyNew(
        "V0",
        {"V0": (None, "V.V0")},
        ({}, "F"),
        original_input_keys=True,
    ) == {"V.V0"}


def test_lazy_check_maps_named_fields_to_their_input():
    assert checkLazyNew(
        "V0_noise_mask",
        {"V0": (None, "V.V0")},
        {},
        original_input_keys=True,
    ) == {"V.V0"}


def test_curve_math_exposes_metadata_fields():
    curve = CurveInput.from_raw({"points": [(0.0, 0.0), (1.0, 2.0)], "interpolation": "linear"})
    decomposed, _ = _curve_math(
        {"V0": curve},
        {},
        'V0 * (V0_interpolation == "linear" ? 2 : 1)',
        'V0_metadata["interpolation"] == "linear" ? V0_points[1][1] : 0',
    )
    assert decomposed.interp(0.5) == pytest.approx(4.0)

    fn_curve, _ = CurveMathNode.execute(
        V={"V0": curve},
        F={},
        mode={"mode": "function", "expression": 'V0_interpolation == "linear" ? V0_points[1][1] : 0'},
    )
    assert fn_curve.interp(0.5) == pytest.approx(2.0)


def test_noise_math_exposes_input_latent_and_seed_fields():
    from more_math.NoiseMathNode import NoiseMathNode

    class MockNoise:
        def __init__(self, seed, value):
            self.seed = seed
            self.value = value

        def generate_noise(self, input_latent):
            return torch.full_like(input_latent["samples"], self.value)

    latent = {
        "samples": torch.ones((1, 2, 2, 2)),
        "noise_mask": torch.full((1, 2, 2, 2), 3.0),
        "batch_index": [4],
    }
    executor, _ = NoiseMathNode.execute(
        Noise='V0_seed + V0_metadata["seed"] + input_latent_noise_mask + input_latent_metadata["batch_index"][0] + input_latent_samples',
        V={"V0": MockNoise(5, 0.0)},
        F={},
    )
    result = executor.generate_noise(latent)
    assert torch.equal(result, torch.full((1, 2, 2, 2), 18.0))


def test_unconnected_stack_is_not_shared_between_runs():
    FloatMathNode.execute("stack_push(0, 1)", {"V0": 0.0}, remember_stack=True)
    _, stack = FloatMathNode.execute("stack_push(0, 1)", {"V0": 0.0}, remember_stack=True)

    assert stack == {0: [1.0]}


@pytest.mark.parametrize("node, value, extra", [
    (ImageMathNode, torch.zeros(2, 4, 4, 3), {"use_compute_device": False}),
    (MaskMathNode, torch.zeros(2, 4, 4), {}),
    (LatentMathNode, {"samples": torch.zeros(2, 4, 4, 4)}, {"use_compute_device": False}),
])
@pytest.mark.parametrize("batching", [0, 1])
def test_stack_across_list_runs(node, value, extra, batching):
    # ComfyUI runs the node once per list item and passes the same stack object every time
    def run(stack, remember):
        return node.execute(V={"V0": value}, F={}, Expression="stack_push(0, 1); V0", batching=batching, remember_stack=remember, stack=stack, **extra)[-1]

    shared = {}
    run(shared, True)
    assert run(shared, True) == {0: [1.0, 1.0]}

    fresh = {}
    first, second = run(fresh, False), run(fresh, False)
    assert fresh == {}
    assert first == second == {0: [1.0]}
    assert first is not second


def test_top_level_return_stops_script():
    assert _visit("x = 1; return 5; x = 2; x", {}) == 5


def test_return_from_loop_inside_function_resumes_caller():
    expression = "f(n) -> { for (i in [1, 2, 3]) { if (i == 2) return i * n; } return 0; }; f(10) + f(1)"
    assert _visit(expression, {}) == 22


def test_break_inside_function_does_not_escape_to_caller_loop():
    with pytest.raises(ValueError, match="outside of a loop"):
        _visit("f() -> { break; }; for (i in [1, 2]) { f(); } 0", {})


def test_tiny_non_zero_values_are_true():
    t = torch.tensor([1e-9, 0.0])

    assert torch.equal(_visit("t ? 1 : 0", {"t": t}), torch.tensor([1.0, 0.0]))
    assert _visit("any(t)", {"t": t}) == 1.0


def test_text_image_synthetic_italic_with_only_empty_lines(monkeypatch):
    visitor_module = importlib.import_module("more_math.Parser.UnifiedMathVisitor")
    default_font = ImageFont.load_default()
    monkeypatch.setattr(visitor_module.ImageFont, "truetype", lambda *args, **kwargs: default_font)
    monkeypatch.setattr(visitor_module, "_find_font", lambda name, tier, weight, italic: None if italic else "mock-font")

    result = _visit('text_image("\\n", "MockFont", 12, 0, 400, 0, 1, 1)', {})

    assert result.ndim == 2


def test_bold_request_prefers_bold_over_semibold(monkeypatch):
    visitor_module = importlib.import_module("more_math.Parser.UnifiedMathVisitor")
    monkeypatch.setattr(visitor_module, "_system_fonts", lambda: [
        ("semibold.ttf", "arialsemibold", "arial", "semibold", False, False),
        ("bold.ttf", "arialbold", "arial", "bold", False, False),
    ])

    assert visitor_module._find_font("Arial", "bold", 700, False) == "bold.ttf"


def test_pad_mode_and_value_choose_the_border():
    assert _visit('pad([[1, 2, 3]], [1, 1], "circular")', {})[0].tolist() == [3, 1, 2, 3, 1]
    assert _visit('pad([[1, 2, 3]], [1, 1], "replicate")', {})[0].tolist() == [1, 1, 2, 3, 3]
    assert _visit('pad([[1, 2, 3]], [1, 1], "constant", 7)', {})[0].tolist() == [7, 1, 2, 3, 7]
    assert _visit("pad([[1, 2, 3]], [1, 1])", {})[0].tolist() == [0, 1, 2, 3, 0]
    with pytest.raises(ValueError):
        _visit('pad([[1, 2, 3]], [1, 1], "diagonal")', {})


def test_histogram_range_defaults_to_the_data():
    assert _visit("histogram([1, 2, 3, 4], 4)", {}).tolist() == [1, 1, 1, 1]
    assert _visit("histogram([1, 2, 3, 4], 2, 0)", {}).tolist() == [1, 3]
    assert _visit("histogram([1, 2, 3, 4], 2, 0, 4)", {}).tolist() == [1, 3]


def test_linspace_endpoint_stops_before_the_last_value():
    assert _visit("linspace(0, 1, 4, false)", {}).tolist() == [0, 0.25, 0.5, 0.75]
    assert _visit("linspace(0, 1, 4)", {}).tolist()[-1] == 1.0
    assert _visit("linspace(0, 1, 1, false)", {}).tolist() == [0]


def test_logspace_base_defaults_to_ten():
    assert _visit("logspace(1, 3, 3)", {}).tolist() == [10, 100, 1000]
    assert _visit("logspace(1, 3, 3, 2)", {}).tolist() == [2, 4, 8]


def test_entropy_dim_returns_one_value_per_slice():
    logits = torch.tensor([[1.0, 2.0, 3.0], [1.0, 1.0, 1.0]])
    per_row = _visit("entropy(logits, 1)", {"logits": logits})
    assert per_row.shape == (2,)
    assert torch.allclose(per_row, torch.tensor([0.8323956, 1.0986123]), atol=1e-4)
    assert isinstance(_visit("entropy(logits)", {"logits": logits}), float)


def test_distance_transform_sampling_sets_the_pixel_spacing():
    mask = "[[[[0, 0, 0], [0, 1, 0], [0, 0, 0]]]]"
    assert _visit(f"distance_transform({mask})", {}).max().item() == 1.0
    assert _visit(f"distance_transform({mask}, 0.5, 3)", {}).max().item() == 3.0
    assert _visit(f"distance_transform({mask}, 0.5, [1, 4])", {}).max().item() == 1.0


def test_curve_closed_repeats_the_first_point():
    closed = _visit("curve(4, [0, 0], [1, 0], (p) -> p, [0], true)", {})
    assert closed.shape == (5, 1)
    assert closed[0].tolist() == closed[-1].tolist()
    assert _visit("curve(4, [0, 0], [1, 0], (p) -> p, [0])", {}).shape == (4, 1)


def test_morphology_iterations_repeat_the_operation():
    dot = "[[[[0, 0, 0, 0, 0], [0, 0, 0, 0, 0], [0, 0, 1, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0]]]]"
    assert _visit(f"dilate({dot}, 3)", {}).sum().item() == 9
    assert _visit(f"dilate({dot}, 3, 2)", {}).sum().item() == 25
    assert _visit(f"erode({dot}, 3, 2)", {}).sum().item() == 0
    assert _visit(f"morph_open({dot}, 3, 2)", {}).sum().item() == 0
    assert _visit(f"morph_close({dot}, 3, 2)", {}).sum().item() == 25
    with pytest.raises(ValueError):
        _visit(f"dilate({dot}, 3, 0)", {})


def test_flatten_and_unique_accept_a_dimension():
    cube = torch.arange(8).reshape(2, 2, 2)
    assert _visit("flatten(cube, 1)", {"cube": cube}).tolist() == [[0, 1, 2, 3], [4, 5, 6, 7]]
    assert _visit("flatten(cube, 2)", {"cube": cube}).shape == (2, 2, 2)
    assert _visit("flatten(cube)", {"cube": cube}).numel() == 8
    rows = torch.tensor([[1, 2], [1, 2], [3, 4]])
    assert _visit("unique(rows, 0)", {"rows": rows}).tolist() == [[1, 2], [3, 4]]


def test_fft_ifft_dimensions_and_normalization():
    values = torch.arange(12, dtype=torch.float32).reshape(3, 4)
    transformed = _visit('fft(values, 1, "ortho")', {"values": values})
    torch.testing.assert_close(transformed, torch.fft.fftn(values, dim=(1,), norm="ortho"))
    transformed = _visit('fft(values, [0, 1], "forward")', {"values": values})
    torch.testing.assert_close(transformed, torch.fft.fftn(values, dim=(0, 1), norm="forward"))

    spectrum = torch.fft.fftn(values, dim=(0,), norm="forward")
    restored = _visit('ifft(spectrum, [3, 4], 0, "forward")', {"spectrum": spectrum})
    torch.testing.assert_close(restored, torch.fft.ifftn(spectrum, dim=(0,), norm="forward").real)

    with pytest.raises(ValueError, match="fft norm"):
        _visit('fft(values, 1, "invalid")', {"values": values})


def test_stft_istft_round_trip_with_window_options():
    signal = torch.randn(2, 64)
    spectrum = _visit('stft(signal, 16, 4, 12, "hann")', {"signal": signal})
    assert spectrum.shape == (2, 9, 17)

    restored = _visit(
        'istft(spectrum, 16, 4, 12, "hann", 64)',
        {"spectrum": spectrum},
    )
    torch.testing.assert_close(restored, signal, atol=1e-5, rtol=1e-5)


def test_complex_construction_components_and_scalar_operations():
    real_values = torch.tensor([3.0, -1.0])
    imag_values = torch.tensor([4.0, 2.0])
    variables = {"real_values": real_values, "imag_values": imag_values}
    values = _visit("complex(real_values, imag_values)", variables)
    torch.testing.assert_close(values, torch.tensor([3 + 4j, -1 + 2j]))
    torch.testing.assert_close(_visit("real(values)", {"values": values}), real_values)
    torch.testing.assert_close(_visit("imag(values)", {"values": values}), imag_values)
    torch.testing.assert_close(_visit("conj(values)", {"values": values}), values.conj())
    torch.testing.assert_close(
        _visit("polar([2, 3], [0, 1.5707963267948966])", {}),
        torch.polar(torch.tensor([2.0, 3.0]), torch.tensor([0.0, math.pi / 2])),
    )
    torch.testing.assert_close(_visit("imag(real_values)", variables), torch.zeros_like(real_values))

    scalar = torch.tensor([3 + 4j])
    torch.testing.assert_close(_visit("abs(scalar)", {"scalar": scalar}), torch.tensor([5.0]))
    torch.testing.assert_close(_visit("angle(scalar)", {"scalar": scalar}), torch.tensor([math.atan2(4, 3)]))
    torch.testing.assert_close(_visit("scalar * scalar", {"scalar": scalar}), torch.tensor([-7 + 24j]))
