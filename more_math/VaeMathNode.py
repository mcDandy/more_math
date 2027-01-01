from inspect import cleandoc
from comfy_api.latest import io
import copy
from .helper_functions import checkLazyNew, first_input
from .Stack import MrmthStack
from .ParseTree import MrmthParseTree
from .modelLikeCommon import calculate_model_patches, patchers_of

class VAEMathNode(io.ComfyNode):
    """
    This node enables the use of math expressions on VAE weights using Autogrow inputs.
    """

    @classmethod
    def define_schema(cls) -> io.Schema:
        return io.Schema(
            node_id="mrmth_ag_VAEMathNode",
            description="Enables math expressions on VAE weights with autogrow support.",
            display_name="VAE Math",
            category="More math/math",
            inputs=[
                io.Autogrow.Input(id="V",template=io.Autogrow.TemplatePrefix(io.Vae.Input("values"), prefix="V", min=1, max=50)),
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
                    tooltip="Evaluates VAE weights as dictionaries. Per-layer and dimension variables are unavailable.",
                ),
                io.Boolean.Input(
                    id="use_compute_device",
                    default=True,
                    display_name="Move tensors to GPU",
                    tooltip="Temporarily copies VAE tensors to the compute device for math and moves the patches back afterwards.",
                ),
                MrmthStack.Input(id="stack", tooltip="Access stack between nodes",optional=True)
            ],
            outputs=[
                io.Vae.Output(),
                MrmthStack.Output(),
            ],
        )

    tooltip = cleandoc(__doc__)

    @classmethod
    def check_lazy_status(cls, Expression, V, F, use_compute_device=True, stack=None, dict_mode=False):
        return list(checkLazyNew(Expression,V,F,original_input_keys=True))

    @classmethod
    def execute(cls, V, F, Expression, length_mismatch="pad", use_compute_device=True, stack=None, dict_mode=False) -> io.NodeOutput:
        # Determine reference VAE
        a = first_input(V, "VAE")
        stack = copy.deepcopy(stack) if stack is not None else {}

        # Weights live in the patchers, so the calculation runs on those instead of the VAE wrappers
        patchers_V = patchers_of(V)
        patches = calculate_model_patches(Expression, patchers_V, F, stack, dict_mode, use_compute_device, length_mismatch)

        # VAE does not have a clone method, so we shallow copy and clone the patcher
        out_vae = copy.copy(a)
        out_vae.patcher = a.patcher.clone()

        if patches:
            out_vae.patcher.add_patches(patches, 1.0, 1.0)

        return (out_vae,stack)
