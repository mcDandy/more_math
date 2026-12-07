import sys
import os
import pytest

# Ensure we can import the module
_here = os.path.abspath(os.path.dirname(__file__))
_project_root = os.path.abspath(os.path.join(_here, os.pardir))
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from more_math.Parser.UnifiedMathVisitor import UnifiedMathVisitor
from more_math.Parser.antlr_router import get_antlr_modules
from more_math.helper_functions import parse_expr
from more_math.ScriptTextWindow import ScriptTextInput
from antlr4 import InputStream, CommonTokenStream

MathExprLexer, MathExprParser, _ = get_antlr_modules()

def parse_and_visit(expr_str, variables):
    lexer = MathExprLexer(InputStream(expr_str))
    stream = CommonTokenStream(lexer)
    parser = MathExprParser(stream)
    tree = parser.start()
    visitor = UnifiedMathVisitor(variables, (1, 64, 64))
    return visitor.visit(tree)

def test_variable_not_found_error():
    try:
        parse_and_visit("x + 1", {})
    except ValueError as e:
        msg = str(e)
        assert "1:0: Variable 'x' not found" in msg
    else:
        raise AssertionError("Expected ValueError not raised")

def test_unknown_function_error():
    with pytest.raises(ValueError) as exc_info:
        parse_and_visit("unknown_func(1)", {})
    msg = str(exc_info.value)
    assert "1:0: Unknown function or variable: unknown_func" in msg

@pytest.mark.parametrize("expression", ["valu + 1", "valu += 1; 0", "valu++; 0", "valu[0] = 1; 0"])
def test_unknown_variable_suggests_close_match(expression):
    with pytest.raises(ValueError, match="Did you mean 'value'\\?"):
        parse_and_visit(expression, {"value": 2})

def test_unknown_function_suggests_close_match():
    with pytest.raises(ValueError, match="Unknown function or variable: transfrom.*Did you mean 'transform'"):
        parse_and_visit("transfrom(1)", {"transform": 1})

@pytest.mark.parametrize("expression", ["x = ; 1", "x = 1 y = 2", "x @ 1"])
def test_parse_expr_rejects_malformed_input(expression):
    with pytest.raises(ValueError, match="Syntax error in expression at line"):
        parse_expr(expression)

def test_script_text_input_validation_rejects_malformed_syntax():
    error = ScriptTextInput.validate_inputs("x = ; 1")
    assert isinstance(error, str)
    assert "Syntax error in expression at line" in error

def test_script_text_input_validation_accepts_valid_syntax():
    assert ScriptTextInput.validate_inputs("x = 1; x + 2") is True

def test_get_value_invalid_arg_error():
    try:
        parse_and_visit("get_value(1, [0])", {})
    except ValueError as e:
        msg = str(e)
        assert "1:0: get_value expects a tensor as first argument" in msg
    else:
        raise AssertionError("Expected ValueError not raised")

def test_conv_arg_count_error():
    try:
        parse_and_visit("conv(1, 1)", {})
    except ValueError as e:
        msg = str(e)
        assert "1:0: conv() requires at least 3 arguments" in msg
    else:
        raise AssertionError("Expected ValueError not raised")

def test_pop_empty_slot_error():
    try:
        parse_and_visit("stack_pop(0)", {})
    except ValueError as e:
        msg = str(e)
        assert "1:0: Pop from empty slot: 0" in msg
    else:
        raise AssertionError("Expected ValueError not raised")

def test_indexed_assignment_not_found_error():
    # Indexed assignment y[0] = 1; requires statement context
    # Try with semicolon and proper statement syntax
    try:
        parse_and_visit("y[0] = 1;", {})
    except ValueError as e:
        msg = str(e)
        assert "Variable 'y' not found" in msg or "not found for indexed assignment" in msg
    else:
        raise AssertionError("Expected ValueError not raised")

def run_tests():
    tests = [
        test_variable_not_found_error,
        test_unknown_function_error,
        test_get_value_invalid_arg_error,
        test_conv_arg_count_error,
        test_pop_empty_slot_error,
        test_indexed_assignment_not_found_error
    ]
    passed = 0
    for test in tests:
        print(f"Running {test.__name__}...")
        try:
            test()
            print("  PASSED")
            passed += 1
        except Exception as e:
            print(f"  FAILED: {e}")
            import traceback
            traceback.print_exc()

    print(f"\n{passed}/{len(tests)} tests passed.")
    if passed < len(tests):
        sys.exit(1)

if __name__ == "__main__":
    run_tests()
