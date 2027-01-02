import pytest
import torch
from more_math.ConditioningMathNode import ConditioningMathNode

def test_conditioning_token_mismatch_padding():
    # a: 77 tokens
    ta = torch.ones((1, 77, 1024))
    da = {"pooled_output": torch.ones((1, 1024))}
    ca = [(ta, da)]

    # b: 154 tokens (e.g. concatenated)
    tb = torch.ones((1, 154, 1024)) * 0.5
    db = {"pooled_output": torch.ones((1, 1024))}
    cb = [(tb, db)]

    # a + b -> result should have 154 tokens
    # tokens 0-76: 1 + 0.5 = 1.5
    # tokens 77-153: 0 + 0.5 = 0.5
    result_list, stack = ConditioningMathNode.execute(V={"V0": ca, "V1": cb}, F={}, Expression="a + b", Expression_pi="a + b", length_mismatch="pad")

    # result_list[0] is a list: [(tensor, dict), ...]
    # Get the first conditioning tuple
    cond_tuple = result_list[0][0]
    res_tensor = cond_tuple[0]
    res_dict = cond_tuple[1]["pooled_output"]
    assert res_tensor.shape == (1, 154, 1024)
    assert torch.allclose(res_tensor[0, :77, :], torch.full((77, 1024), 1.5))
    assert torch.allclose(res_tensor[0, 77:, :], torch.full((77, 1024), 0.5))

    # Pooled output check
    assert res_dict.shape == (1, 1024)

    assert torch.allclose(res_dict, torch.full((1, 1024), 2.0))

def test_conditioning_node_reads_named_fields():
    tensor = torch.ones((1, 2, 3))
    attention_mask = torch.full((1, 2, 3), 2.0)
    pooled_output = torch.full((1, 3), 4.0)
    conditioning = [(tensor, {"attention_mask": attention_mask, "pooled_output": pooled_output, "scale": 2.0})]

    result_list, _ = ConditioningMathNode.execute(
        V={"V0": conditioning},
        F={},
        Expression="V0 + V0_attention_mask * V0_metadata[\"scale\"]",
        Expression_pi="V0_pooled_output + 1",
        use_compute_device=False,
    )

    result_tensor, result_metadata = result_list[0][0]
    assert torch.equal(result_tensor, tensor + attention_mask * 2.0)
    assert torch.equal(result_metadata["pooled_output"], pooled_output + 1)
    assert torch.equal(result_metadata["attention_mask"], attention_mask)

def test_conditioning_tensor_is_named_in_pooled_output_expression():
    conditioning = [(torch.ones((1, 2, 3)), {"pooled_output": torch.full((1, 3), 4.0), "scale": 2.0})]
    # The second input has no pooled output, so it is only reachable as V1_tensor.
    other = [(torch.full((1, 2, 3), 3.0), {"scale": 3.0})]

    result_list, _ = ConditioningMathNode.execute(
        V={"V0": conditioning, "V1": other},
        F={},
        Expression="V0_tensor * V1_scale",
        Expression_pi="V0_pooled_output + V1_tensor / V0_scale",
        use_compute_device=False,
    )

    result_tensor, result_metadata = result_list[0][0]
    assert torch.equal(result_tensor, torch.full((1, 2, 3), 3.0))
    assert torch.equal(result_metadata["pooled_output"], torch.full((1, 2, 3), 5.5))

def test_conditioning_pooled_output_defaults_to_zero():
    conditioning = [(torch.ones((1, 2, 3)), {"scale": 2.0})]

    result_list, _ = ConditioningMathNode.execute(
        V={"V0": conditioning},
        F={},
        Expression="V0_tensor",
        Expression_pi="V0_metadata[\"scale\"]",
        use_compute_device=False,
    )

    result_tensor, result_metadata = result_list[0][0]
    assert torch.equal(result_tensor, torch.ones((1, 2, 3)))
    assert torch.equal(result_metadata["pooled_output"], torch.zeros([1]))

def test_conditioning_none_pooled_output_is_not_exposed():
    conditioning = [(torch.ones((1, 2, 3)), {"pooled_output": None, "scale": 2.0})]

    with pytest.raises(ValueError, match="Variable 'V0_pooled_output' not found"):
        ConditioningMathNode.execute(
            V={"V0": conditioning},
            F={},
            Expression="V0_pooled_output",
            Expression_pi="V0",
            use_compute_device=False,
        )

if __name__ == "__main__":
    test_conditioning_token_mismatch_padding()
    test_conditioning_node_reads_named_fields()
    test_conditioning_tensor_is_named_in_pooled_output_expression()
    test_conditioning_pooled_output_defaults_to_zero()
    test_conditioning_none_pooled_output_is_not_exposed()
    print("Test passed!")
