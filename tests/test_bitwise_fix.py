"""Test bitwise operations on floating-point and integer tensors."""
import torch
from more_math.Parser.UnifiedMathVisitor import UnifiedMathVisitor


def test_bitwise_xor_float():
    """Test XOR with float tensors."""
    a = torch.tensor([1.0, 2.0, 3.0], dtype=torch.float32)
    b = torch.tensor([4.0, 5.0, 6.0], dtype=torch.float32)
    visitor = UnifiedMathVisitor({"a": a, "b": b})

    result = visitor._bitwise_op(a, b, torch.bitwise_xor, lambda x, y: x ^ y)
    torch.testing.assert_close(result, torch.tensor([5.0, 7.0, 5.0]))


def test_bitwise_and_float():
    """Test AND with float tensors."""
    a = torch.tensor([15.0, 14.0, 13.0], dtype=torch.float32)
    b = torch.tensor([7.0, 3.0, 1.0], dtype=torch.float32)
    visitor = UnifiedMathVisitor({"a": a, "b": b})

    result = visitor._bitwise_op(a, b, torch.bitwise_and, lambda x, y: x & y)
    torch.testing.assert_close(result, torch.tensor([7.0, 2.0, 1.0]))


def test_bitwise_or_float():
    """Test OR with float tensors."""
    a = torch.tensor([15.0, 14.0, 13.0], dtype=torch.float32)
    b = torch.tensor([7.0, 3.0, 1.0], dtype=torch.float32)
    visitor = UnifiedMathVisitor({"a": a, "b": b})

    result = visitor._bitwise_op(a, b, torch.bitwise_or, lambda x, y: x | y)
    torch.testing.assert_close(result, torch.tensor([15.0, 15.0, 13.0]))


def test_bitwise_not_float():
    """Test NOT with float tensors."""
    a = torch.tensor([1.0, 2.0, 3.0], dtype=torch.float32)
    visitor = UnifiedMathVisitor({"a": a})

    result = visitor._bitwise_not(a)
    torch.testing.assert_close(result, torch.tensor([-2.0, -3.0, -4.0]))


def test_int_tensors_preserved():
    """Ensure int tensor dtypes and values are preserved."""
    a = torch.tensor([15, 14, 13], dtype=torch.int16)
    b = torch.tensor([7, 3, 1], dtype=torch.int16)
    visitor = UnifiedMathVisitor({"a": a, "b": b})

    result = visitor._bitwise_op(a, b, torch.bitwise_and, lambda x, y: x & y)
    torch.testing.assert_close(result, torch.tensor([7, 2, 1], dtype=torch.int16))
