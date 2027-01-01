from inspect import cleandoc
from comfy_api.latest import io
from .helper_functions import checkLazyNew, first_input
from .Stack import MrmthStack
from .ParseTree import MrmthParseTree
import copy
from .modelLikeCommon import calculate_model_patches


class ModelMathNode(io.ComfyNode):
    """
    This node enables the use of math expressions on Model weights (state_dict) using Autogrow inputs.
    Functionally acts as a custom model merge.
    """

    @classmethod
    def define_schema(cls) -> io.Schema:
        return io.Schema(
            node_id="mrmth_ag_ModelMathNode",
            description="Enables math expressions on model weights with autogrow support.",
            display_name="Model Math",
            category="More math/math",
            inputs=[
                io.Autogrow.Input(id="V",template=io.Autogrow.TemplatePrefix(io.Model.Input("values"), prefix="V", min=1, max=50)),
                io.Autogrow.Input(id="F", template=io.Autogrow.TemplatePrefix(io.Float.Input("float", default=0.0, optional=True, lazy=True, force_input=True), prefix="F", min=1, max=50)),
                io.MultiType.Input(
                    io.String.Input("Expression", default="V0", multiline=False),
                    types=[io.String,MrmthParseTree],
                    tooltip="Expression to apply on weights",
                ),
                io.Combo.Input(
                    id="length_mismatch",
                    options=["do nothing", "error", "tile", "pad"],
                    display_name="on size mismatch",
                    default="pad",
                    tooltip="How inputs with different layer counts are aligned: pad merges the union and zero-fills missing layers, do nothing keeps only the first model's layers, tile repeats an input's layers to cover the union, error fails before evaluating."
                ),
                io.Boolean.Input(
                    id="dict_mode",
                    default=False,
                    display_name="Dictionary mode",
                    tooltip="Evaluates model weights as dictionaries. Per-layer and dimension variables are unavailable.",
                ),
                io.Boolean.Input(
                    id="use_compute_device",
                    default=True,
                    display_name="Move tensors to GPU",
                    tooltip="Temporarily copies model tensors to the compute device for math and moves the patches back afterwards.",
                ),
                MrmthStack.Input(id="stack", tooltip="Access stack between nodes",optional=True)
            ],
            outputs=[
                io.Model.Output(),
                MrmthStack.Output(),

            ],
        )

    tooltip = cleandoc(__doc__)

    @classmethod
    def check_lazy_status(cls, Expression, V, F, use_compute_device=True, stack=None, dict_mode=False):
        return list(checkLazyNew(Expression,V,F,original_input_keys=True))

    @classmethod
    def execute(cls, V, F, Expression, length_mismatch="pad", use_compute_device=True, stack=None, dict_mode=False) -> io.NodeOutput:
        # Determine reference model for cloning
        a = first_input(V, "model")
        stack = copy.deepcopy(stack) if stack is not None else {}

        patches = calculate_model_patches(Expression, V, F, stack, dict_mode, use_compute_device, length_mismatch)

        out_model = a.clone()
        if patches:
            out_model.add_patches(patches, 1.0, 1.0)
        return (out_model,stack)
