import os
import sys

_here = os.path.abspath(os.path.dirname(__file__))
_project_root = os.path.abspath(os.path.join(_here, os.pardir))
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

_comfy_root = os.path.abspath(os.path.join(_here, "../../.."))
if _comfy_root not in sys.path:
    sys.path.insert(0, _comfy_root)

import torch

from more_math.Parser.UnifiedMathVisitor import UnifiedMathVisitor
from more_math.Parser.antlr_router import get_antlr_modules
from antlr4 import InputStream, CommonTokenStream

MathExprLexer, MathExprParser, _ = get_antlr_modules()


def parse_and_visit(expr_str, a_val):
    lexer = MathExprLexer(InputStream(expr_str))
    stream = CommonTokenStream(lexer)
    parser = MathExprParser(stream)
    visitor = UnifiedMathVisitor({"a": a_val}, a_val.shape)
    return visitor.visit(parser.expr())


def center_kernel(size):
    """List kernel holding a single 1 in the middle, which makes the convolution an identity."""
    kernel = [0] * size
    kernel[size // 2] = 1
    return kernel


def delta(shape, index):
    tensor = torch.zeros(*shape)
    tensor[index] = 1.0
    return tensor


def test_conv_1d():
    """
    Test 1D convolution.
    Input: [Batch, Length, Channels] = [1, 10, 4]
    Kernel: 1D size 3
    """
    shape = (1, 10, 4)
    a = torch.randn(*shape)
    res = parse_and_visit("ezconvolution(a, 3, 1.0)", a)
    assert res.shape == shape
    # Channels-last: every interior output sums the 3 neighbouring steps along length.
    assert torch.allclose(res[:, 1:-1, :], a[:, :-2, :] + a[:, 1:-1, :] + a[:, 2:, :])
    # A center tap alone must return the input untouched.
    assert torch.equal(parse_and_visit(f"ezconvolution(a, 3, {center_kernel(3)})", a), a)


def test_conv_3d():
    """
    Test 3D convolution.
    Input: [Batch, Depth, Height, Width, Channels] = [1, 5, 32, 32, 4]
    Kernel: 3D size 3x3x3
    """
    shape = (1, 5, 32, 32, 4)
    a = torch.randn(*shape)
    res = parse_and_visit("ezconvolution(a, 3, 3, 3, 1.0)", a)
    assert res.shape == shape
    assert torch.equal(parse_and_visit(f"ezconvolution(a, 3, 3, 3, {center_kernel(27)})", a), a)


def test_conv_arbitrary_batch():
    """
    Test generic tensor with extra batch dims.
    Input: [B1, B2, H, W, C] = [2, 2, 16, 16, 4] -> Should be treated as Batch=4
    """
    shape = (2, 2, 16, 16, 4)
    a = torch.randn(*shape)
    res = parse_and_visit("ezconvolution(a, 3, 3, 1.0)", a)
    assert res.shape == shape
    # Flattening the extra batch dims and restoring them must not shuffle values.
    assert torch.equal(parse_and_visit(f"ezconvolution(a, 3, 3, {center_kernel(9)})", a), a)


def test_conv_list_kernel():
    """
    Test conv with list kernel (Regression test for float64 mismatch).
    Kernel: 3x3x3 list of floats.
    """
    shape = (1, 5, 10, 10, 4)  # [B, D, H, W, C]
    # 3x3x3 kernel = 27 elements, 17 of them non-zero
    kernel_list = [1, 1, 1, 1, 0, 1, 1, 1, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 1, 1, 1, 0, 1, 1, 1, 1]
    expr = f"ezconvolution(a, 3, 3, 3, {kernel_list})/8"
    res = parse_and_visit(expr, torch.randn(*shape))
    assert res.shape == shape
    assert res.dtype == torch.float32
    # Away from the zero-padded border all 17 taps land, so a ones input gives 17/8.
    inner = parse_and_visit(expr, torch.ones(*shape))[:, 1:-1, 1:-1, 1:-1, :]
    assert torch.allclose(inner, torch.full_like(inner, 17 / 8))


def test_conv_audio():
    """
    Test 1D conv on Audio [B, C, L].
    Input: [1, 2, 100]. Kernel: 3.
    Should be treated as Channels First -> [B, L, C].
    Output should preserve Channels First [B, 2, 100].
    """
    shape = (1, 2, 100)  # [B, C, L] (L >> C)
    a = torch.randn(*shape)
    res = parse_and_visit("ezconvolution(a, 3, 1.0)", a)
    assert res.shape == shape
    # Channels first: the window runs along the last dim, not over the 2 channels.
    assert torch.allclose(res[:, :, 1:-1], a[:, :, :-2] + a[:, :, 1:-1] + a[:, :, 2:])
    assert torch.equal(parse_and_visit(f"ezconvolution(a, 3, {center_kernel(3)})", a), a)


def test_conv_deep_latent():
    """
    Test 3D conv on Deep Latent [B, 32, H, W] (User request).
    Input: [1, 32, 16, 16]. Kernel: 3x3x3.
    Four dims for three spatial dims leaves one channel, so depth=32 and
    the output carries that channel explicitly: [B, 32, 16, 16, 1].
    """
    shape = (1, 32, 16, 16)
    a = torch.randn(*shape)
    res = parse_and_visit("ezconvolution(a, 3, 3, 3, 1.0)", a)
    assert res.shape == (1, 32, 16, 16, 1)
    assert torch.equal(parse_and_visit(f"ezconvolution(a, 3, 3, 3, {center_kernel(27)})", a), a.unsqueeze(-1))


def test_conv_padding():
    """
    Test padding consistency, especially for even kernels.
    Input: [1, 10, 10, 1]. Kernel: 4x4.
    Should produce [1, 10, 10, 1] output (Same padding).
    """
    shape = (1, 10, 10, 1)
    res = parse_and_visit("ezconvolution(a, 4, 4, 1.0)", torch.randn(*shape))
    assert res.shape == shape
    # An even kernel pads (2, 1) to keep the size, so a dot at 5,5 lights rows and columns 4..7.
    expected = torch.zeros(*shape)
    expected[:, 4:8, 4:8, 0] = 1.0
    assert torch.equal(parse_and_visit("ezconvolution(a, 4, 4, 1.0)", delta(shape, (0, 5, 5, 0))), expected)


def test_conv_complex_padding():
    """
    Test asymmetric padding with mixed odd/even kernel sizes.
    Kernel: (3, 4). Input: (1, 10, 10, 1).
    Should produce (1, 10, 10, 1).
    """
    shape = (1, 10, 10, 1)
    res = parse_and_visit("ezconvolution(a, 3, 4, 1.0)", torch.randn(*shape))
    assert res.shape == shape
    # size_x pads (1, 1) along width, size_y pads (2, 1) along height.
    expected = torch.zeros(*shape)
    expected[:, 4:8, 4:7, 0] = 1.0
    assert torch.equal(parse_and_visit("ezconvolution(a, 3, 4, 1.0)", delta(shape, (0, 5, 5, 0))), expected)


def test_conv_3d_asymmetric():
    """
    Test 3D conv with asymmetric spatial dims.
    Input: [1, 6, 8, 10, 1]. Kernel: 3x3x5 with size_x, size_y, size_z.
    """
    shape = (1, 6, 8, 10, 1)  # [B, D, H, W, C]
    a = torch.randn(*shape)
    res = parse_and_visit("ezconvolution(a, 3, 3, 5, 1.0)", a)
    assert res.shape == shape
    assert torch.equal(parse_and_visit(f"ezconvolution(a, 3, 3, 5, {center_kernel(45)})", a), a)
    # The long 5-tap kernel is size_z, so it spreads along depth, not over H or W.
    expected = torch.zeros(*shape)
    expected[:, 1:6, 3:6, 4:7, 0] = 1.0
    assert torch.equal(parse_and_visit("ezconvolution(a, 3, 3, 5, 1.0)", delta(shape, (0, 3, 4, 5, 0))), expected)


if __name__ == "__main__":
    try:
        test_conv_1d()
        test_conv_3d()
        test_conv_arbitrary_batch()
        test_conv_list_kernel()
        test_conv_audio()
        test_conv_deep_latent()
        test_conv_padding()
        test_conv_complex_padding()
        test_conv_3d_asymmetric()
        print("All Conv tests passed!")
    except Exception:
        import traceback

        traceback.print_exc()
        sys.exit(1)
