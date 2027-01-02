from .SigmasMathNode import SigmasMathNode
from .GuiderMathNode import GuiderMathNode
from .deprecated.NoiseMathNode import NoiseMathNodeOLD
from .deprecated.AudioMathNode import AudioMathNodeOLD
from .deprecated.ConditioningMathNode import ConditioningMathNodeOLD
from .deprecated.ImageMathNode import ImageMathNodeOLD
from .deprecated.LatentMathNode import LatentMathNodeOLD
from .deprecated.MaskMathNode import MaskMathNodeOLD
from .deprecated.ModelMathNode import ModelMathNodeOLD
from .deprecated.VaeMathNode import VAEMathNodeOLD
from .deprecated.ClipMathNode import CLIPMathNodeOLD
from .deprecated.VideoMathNode import VideoMathNodeOLD
from .deprecated.FloatMathNode import FloatMathNodeOLD

from .FloatMathNode import FloatMathNode
from .IntMathNode import IntMathNode
from .ConditioningMathNode import ConditioningMathNode
from .LatentMathNode import LatentMathNode
from .ImageMathNode import ImageMathNode
from .MaskMathNode import MaskMathNode
from .VideoMathNode import VideoMathNode
from .ModelMathNode import ModelMathNode
from .VaeMathNode import VAEMathNode
from .ClipMathNode import CLIPMathNode
from .LoraMathNode import LoraMathNode
from .SpectrogramToAudioNode import SpectrogramToAudio
from .AudioToSpectrogramNode import AudioToSpectrogram

from .NoiseMathNode import NoiseMathNode
from .CurveMathNode import CurveMathNode
from .AudioMathNode import AudioMathNode
from .StringMathNode import StringMathNode
from .SelectiveGuiderMathNode import SelectiveGuiderMathNode
from .StackUnBatcher import StackUnBatcher

from .ScriptTextWindow import ScriptTextInput
from .BatchLoraNode import BatchLoraNode
from .BatchLoraHooksNode import BatchLoraHooksNode

from comfy_api.latest import ComfyExtension, io


class IntToFloatNode(io.ComfyNode):
    """
    Converts int to float.
    """

    @classmethod
    def define_schema(cls) -> io.Schema:
        """ """
        return io.Schema(
            node_id="mrmth_IntToFloat",
            description="Converts an Int into a Float.",
            display_name="Int -> Float",
            category="More math/converters",
            inputs=[
                io.Int.Input(id="value", default=0),
            ],
            outputs=[
                io.Float.Output(),
            ],
        )

    @classmethod
    def execute(cls, value):
        return (float(value),)


class FloatToIntNode(io.ComfyNode):
    """
    Converts float to int.
    """

    @classmethod
    def define_schema(cls) -> io.Schema:
        """ """
        return io.Schema(
            node_id="mrmth_FloatToInt",
            description="Converts a Float into an Int.",
            category="More math/converters",
            display_name="Float -> Int",
            inputs=[
                io.Float.Input(id="value", default=0.0),
            ],
            outputs=[
                io.Int.Output(),
            ],
        )

    @classmethod
    def execute(cls, value):
        return (int(value),)

class BoolToIntNode(io.ComfyNode):
    """
    Converts bool to int.
    """

    @classmethod
    def define_schema(cls) -> io.Schema:
        """ """
        return io.Schema(
            node_id="mrmth_BoolToInt",
            description="Converts a Bool into an Int.",
            display_name="Bool -> Int",
            category="More math/converters",
            inputs=[
                io.Boolean.Input(id="value", default=False),
            ],
            outputs=[
                io.Int.Output(),
            ],
        )

    @classmethod
    def execute(cls, value):
        return (int(value),)


class IntToBoolNode(io.ComfyNode):
    """
    Converts int to bool.
    """

    @classmethod
    def define_schema(cls) -> io.Schema:
        """ """
        return io.Schema(
            node_id="mrmth_IntToBool",
            description="Converts an Int into a Bool.",
            category="More math/converters",
            display_name="Int -> bool",
            inputs=[
                io.Int.Input(id="value", default=0),
            ],
            outputs=[
                io.Boolean.Output(),
            ],
        )

    @classmethod
    def execute(cls, value):
        return (bool(value),)


class MoreMathExtension(ComfyExtension):
    def __init__(self):
        pass

    @classmethod
    async def get_node_list(self) -> list[type[io.ComfyNode]]:
        return [
            ConditioningMathNode,
            ConditioningMathNodeOLD,
            ModelMathNode,
            ModelMathNodeOLD,
            CLIPMathNode,
            CLIPMathNodeOLD,
            VAEMathNode,
            VAEMathNodeOLD,
            LoraMathNode,
            LatentMathNode,
            LatentMathNodeOLD,
            ImageMathNode,
            ImageMathNodeOLD,
            MaskMathNode,
            MaskMathNodeOLD,
            FloatMathNode,
            FloatMathNodeOLD,
            IntMathNode,
            NoiseMathNodeOLD,
            IntToFloatNode,
            FloatToIntNode,
            BoolToIntNode,
            IntToBoolNode,
            AudioMathNodeOLD,
            VideoMathNode,
            VideoMathNodeOLD,
            AudioToSpectrogram,
            SpectrogramToAudio,
            SigmasMathNode,
            GuiderMathNode,
            NoiseMathNode,
            CurveMathNode,
            AudioMathNode,
            StringMathNode,
            ScriptTextInput,
            SelectiveGuiderMathNode,
            StackUnBatcher,
            BatchLoraNode,
            BatchLoraHooksNode
        ]


async def comfy_entrypoint() -> MoreMathExtension:
    return MoreMathExtension()
