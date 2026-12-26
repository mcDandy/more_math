"""Test bitwise operations on floating-point and integer tensors."""
from types import SimpleNamespace

import torch
from more_math.Parser.UnifiedMathVisitor import UnifiedMathVisitor

_BITWISE_CTX = SimpleNamespace(start=SimpleNamespace(line=0, column=0))


def test_bitwise_xor_float():
    """Test XOR with float tensors."""
    a = torch.tensor([1.0, 2.0, 3.0], dtype=torch.float32)
    b = torch.tensor([4.0, 5.0, 6.0], dtype=torch.float32)
    visitor = UnifiedMathVisitor({"a": a, "b": b})

    result = visitor._bitwise_op(a, b, torch.bitwise_xor, lambda x, y: x ^ y, _BITWISE_CTX)
    expected = torch.bitwise_xor(a.view(torch.int32), b.view(torch.int32)).view(torch.float32)
    torch.testing.assert_close(result, expected, equal_nan=True)


def test_bitwise_and_float():
    """Test AND with float tensors."""
    a = torch.tensor([15.0, 14.0, 13.0], dtype=torch.float32)
    b = torch.tensor([7.0, 3.0, 1.0], dtype=torch.float32)
    visitor = UnifiedMathVisitor({"a": a, "b": b})

    result = visitor._bitwise_op(a, b, torch.bitwise_and, lambda x, y: x & y, _BITWISE_CTX)
    expected = torch.bitwise_and(a.view(torch.int32), b.view(torch.int32)).view(torch.float32)
    torch.testing.assert_close(result, expected, equal_nan=True)


def test_bitwise_or_float():
    """Test OR with float tensors."""
    a = torch.tensor([15.0, 14.0, 13.0], dtype=torch.float32)
    b = torch.tensor([7.0, 3.0, 1.0], dtype=torch.float32)
    visitor = UnifiedMathVisitor({"a": a, "b": b})

    result = visitor._bitwise_op(a, b, torch.bitwise_or, lambda x, y: x | y, _BITWISE_CTX)
    expected = torch.bitwise_or(a.view(torch.int32), b.view(torch.int32)).view(torch.float32)
    torch.testing.assert_close(result, expected, equal_nan=True)


def test_bitwise_not_float():
    """Test NOT with float tensors."""
    a = torch.tensor([1.0, 2.0, 3.0], dtype=torch.float32)
    visitor = UnifiedMathVisitor({"a": a})

    result = visitor._bitwise_not(a)
    expected = torch.bitwise_not(a.view(torch.int32)).view(torch.float32)
    torch.testing.assert_close(result, expected, equal_nan=True)


def test_int_tensors_preserved():
    """Ensure int tensor dtypes and values are preserved."""
    a = torch.tensor([15, 14, 13], dtype=torch.int16)
    b = torch.tensor([7, 3, 1], dtype=torch.int16)
    visitor = UnifiedMathVisitor({"a": a, "b": b})

    result = visitor._bitwise_op(a, b, torch.bitwise_and, lambda x, y: x & y, _BITWISE_CTX)
    torch.testing.assert_close(result, torch.tensor([7, 2, 1], dtype=torch.int16))
