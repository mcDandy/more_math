import pytest
import torch
from fractions import Fraction
from comfy_api.latest import InputImpl, Types
from more_math.ImageMathNode import ImageMathNode
from more_math.AudioMathNode import AudioMathNode
from more_math.LatentMathNode import LatentMathNode
from more_math.VideoMathNode import VideoMathNode
from more_math.helper_functions import normalize_to_common_shape

def test_normalize_broadcast_unit_dim():
    # a: (1, 1, 4, 4), b: (1, 1, 1, 1)
    a = torch.ones((1, 1, 4, 4))
    b = torch.ones((1, 1, 1, 1)) * 0.5

    # Broadcast b to match a
    an, bn = normalize_to_common_shape(a, b, mode="tile")

    assert bn.shape == (1, 1, 4, 4)
    assert torch.all(bn == 0.5)

def test_normalize_pad_unit_dim():
    # a: (1, 1, 4, 4), b: (1, 1, 1, 1)
    a = torch.ones((1, 1, 4, 4))
    b = torch.ones((1, 1, 1, 1)) * 0.5

    # Pad b to match a (should be top-left)
    an, bn = normalize_to_common_shape(a, b, mode="pad")

    assert bn.shape == (1, 1, 4, 4)
    assert bn[0, 0, 0, 0] == 0.5
    assert bn[0, 0, 0, 1] == 0.0

def test_image_node_broadcasting_pixel():
    # Single red pixel (1, 1, 1, 3) broadcast into (1, 512, 512, 3)
    a = torch.zeros((1, 512, 512, 3))
    b = torch.tensor([[[[1.0, 0.0, 0.0]]]])

    # Broadcast mode: fills entire image with red
    result_list, stack = ImageMathNode.execute(V={"V0": a, "V1": b}, F={}, Expression="a + b", length_mismatch="tile")
    result = result_list[0]
    assert result.shape == (1, 512, 512, 3)
    assert result[0,255,255,0] == 1.0
    assert torch.allclose(result, torch.tensor([1.0, 0.0, 0.0]).view(1, 1, 1, 3))

def test_image_node_broadcasting_stretch():
    # Stretching a 1-wide column (red) across a 512-wide zero field
    # a: (1, 512, 512, 3), b: (1, 512, 1, 3)
    a = torch.zeros((1, 512, 512, 3))
    b = torch.ones((1, 512, 1, 3)) * torch.tensor([1.0, 0.0, 0.0])

    result_list, stack = ImageMathNode.execute(V={"V0": a, "V1": b}, F={}, Expression="a + b", length_mismatch="tile")
    result = result_list[0]
    assert result.shape == (1, 512, 512, 3)
    # Check middle pixel to ensure it broadcasted horizontally
    assert torch.allclose(result[0, 256, 256, :], torch.tensor([1.0, 0.0, 0.0]))

def test_audio_node_broadcasting_channels():
    # a: stereo (1, 2, 100), b: mono (1, 1, 100)
    a_bg = torch.zeros((1, 2, 100))
    b_fg = torch.ones((1, 1, 100)) * 0.5

    a = {"waveform": a_bg, "sample_rate": 44100}
    b = {"waveform": b_fg, "sample_rate": 44100}

    # Executing AudioMathNode with broadcast should make both channels 0.5
    result_list, stack = AudioMathNode.execute(V={"V0": a, "V1": b}, F={}, Expression="a + b", length_mismatch="tile")
    result_dict = result_list[0]
    result = result_dict["waveform"]
    assert result.shape == (1, 2, 100)
    assert torch.all(result == 0.5)

def test_latent_node_broadcasting_spatial():
    # a: (1, 4, 64, 64), b: (1, 4, 1, 1)
    a_in = {"samples": torch.zeros((1, 4, 64, 64))}
    b_in = {"samples": torch.ones((1, 4, 1, 1)) * 0.7}

    result_list, stack = LatentMathNode.execute(V={"V0": a_in, "V1": b_in}, F={}, Expression="a + b", length_mismatch="tile", batching=0)
    result_dict = result_list[0]
    result = result_dict["samples"]
    assert result.shape == (1, 4, 64, 64)
    assert torch.all(result == 0.7)

def test_latent_node_reads_named_fields_without_changing_them():
    samples = torch.ones((1, 2, 2, 2))
    noise_mask = torch.tensor([[[[1.0, 0.5], [0.0, 1.0]]]])
    latent = {
        "samples": samples,
        "noise_mask": noise_mask,
        "scale": 2.0,
        "batch_index": [1],
    }

    result_list, _ = LatentMathNode.execute(
        V={"V0": latent},
        F={},
        Expression="V0_samples + V0_noise_mask * V0_metadata[\"scale\"] + V0_batch_index[0]",
        batching=0,
        use_compute_device=False,
    )

    result = result_list[0]
    assert torch.equal(result["samples"], samples + noise_mask * 2.0 + 1)
    assert result["noise_mask"] is noise_mask
    assert result["batch_index"] == [1]

def test_latent_node_field_names_belong_to_one_input():
    inputs = {
        "V0": {"samples": torch.ones([1, 1, 2, 2]), "extra": 2.0},
        "V1": {"samples": torch.ones([1, 1, 2, 2]) * 3, "other": 5.0},
    }

    result_list, _ = LatentMathNode.execute(
        V=inputs,
        F={},
        Expression="V0_extra + V1_other",
        batching=0,
        use_compute_device=False,
    )

    result = result_list[0]
    assert torch.equal(result["samples"], torch.full([1, 1, 2, 2], 7.0))
    # The result keeps the first input's fields, not the second input's.
    assert result["extra"] == 2.0
    assert "other" not in result

    # V1 has no 'extra' key, so V0_extra is not visible through the second input.
    with pytest.raises(ValueError, match="Variable 'V1_extra' not found"):
        LatentMathNode.execute(
            V=inputs,
            F={},
            Expression="V1_extra",
            batching=0,
            use_compute_device=False,
        )

def test_audio_node_reads_named_fields():
    audio = {"waveform": torch.ones((1, 2, 4)), "sample_rate": 16000, "custom": 3.0}
    other = {"waveform": torch.ones((1, 1, 8)) * 5, "sample_rate": 44100}

    result_list, _ = AudioMathNode.execute(
        V={"V0": audio, "V1": other},
        F={},
        Expression='V0_waveform + V0_sample_rate / 8000 + V0_metadata["custom"]',
        length_mismatch="tile",
    )

    result = result_list[0]
    # V0_waveform is the normalized waveform of the current expression, like V0.
    assert torch.equal(result["waveform"], torch.full((1, 2, 8), 6.0))
    assert result["sample_rate"] == 16000

def test_audio_node_defaults_missing_sample_rate_field():
    audio = {"waveform": torch.ones((1, 2, 4))}

    result_list, _ = AudioMathNode.execute(
        V={"V0": audio},
        F={},
        Expression="V0_waveform + V0_sample_rate - V0sr",
        length_mismatch="error",
        use_compute_device=False,
    )

    assert torch.equal(result_list[0]["waveform"], torch.ones((1, 2, 4)))
    assert result_list[0]["sample_rate"] == 44100

def test_video_node_reads_named_fields():
    video = InputImpl.VideoFromComponents(
        Types.VideoComponents(
            images=torch.ones(2, 3, 4, 4),
            frame_rate=Fraction(24, 1),
            audio={"waveform": torch.ones(1, 2, 8), "sample_rate": 48000},
            metadata={"author": 3.0},
        )
    )

    result, _ = VideoMathNode.execute(
        V={"V0": video},
        F={},
        Expression='V0_images * V0_metadata["metadata"]["author"] + V0_frame_rate - V0',
        Expression_pi='V0_audio + V0_metadata["frame_rate"]',
    )

    components = result.get_components()
    assert torch.equal(components.images, torch.full((2, 3, 4, 4), 26.0))
    assert torch.equal(components.audio["waveform"], torch.full((1, 2, 8), 25.0))
    assert components.audio["sample_rate"] == 48000
    assert float(components.frame_rate) == 24.0
    assert components.metadata == {"author": 3.0}

def test_video_node_fetches_components_once_per_input():
    class CountingVideo:
        def __init__(self, components):
            self._components = components
            self.calls = 0

        def get_components(self):
            self.calls += 1
            return self._components

    video = CountingVideo(
        Types.VideoComponents(
            images=torch.ones(2, 3, 4, 4),
            frame_rate=Fraction(24, 1),
            audio={"waveform": torch.ones(1, 2, 8), "sample_rate": 48000},
            metadata={"author": 2.0},
        )
    )

    result, _ = VideoMathNode.execute(
        V={"V0": video},
        F={},
        Expression="V0_images + V0_frame_rate",
        Expression_pi="V0_audio",
        use_compute_device=False,
    )

    assert video.calls == 1
    assert torch.equal(result.get_components().images, torch.full((2, 3, 4, 4), 25.0))

if __name__ == "__main__":
    test_normalize_broadcast_unit_dim()
    test_normalize_pad_unit_dim()
    test_image_node_broadcasting_pixel()
    test_image_node_broadcasting_stretch()
    test_audio_node_broadcasting_channels()
    test_latent_node_broadcasting_spatial()
    test_latent_node_reads_named_fields_without_changing_them()
    test_latent_node_field_names_belong_to_one_input()
    test_audio_node_reads_named_fields()
    test_audio_node_defaults_missing_sample_rate_field()
    test_video_node_reads_named_fields()
    test_video_node_fetches_components_once_per_input()
    print("All comprehensive broadcasting tests passed!")
