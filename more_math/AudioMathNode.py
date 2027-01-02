from .helper_functions import (
    generate_dim_variables,
    parse_expr,
    getIndexTensorAlongDim,
    as_tensor,
    normalize_to_common_shape,
    make_zero_like,
    set_v_variables,
    set_f_variables,
    checkLazyNew,
    get_tensor_device,
    move_to_device,
    get_metadata_variables,
)
from .Parser.UnifiedMathVisitor import UnifiedMathVisitor
from comfy_api.latest import io
import comfy
import torch
from .Stack import MrmthStack
import copy
from .ParseTree import MrmthParseTree

class AudioMathNode(io.ComfyNode):
    """
    Enables math expressions on Audio.

    Inputs:
        V: Autogrow audio inputs (V0, V1, ...)
        F: Autogrow float inputs (F0, F1, ...)
        Expression: Expression
    """

    @classmethod
    def define_schema(cls) -> io.Schema:
        return io.Schema(
            node_id="mrmth_ag_AudioMathNode",
            description="Enables math expressions on Audio with autogrow support.",
            category="More math/math",
            display_name="Audio math",
            inputs=[
                io.Autogrow.Input(id="V",template=io.Autogrow.TemplatePrefix(io.Audio.Input("values", optional=True), prefix="V", min=1, max=50)),
                io.Autogrow.Input(id="F", template=io.Autogrow.TemplatePrefix(io.Float.Input("float", default=0.0, optional=True, lazy=True, force_input=True), prefix="F", min=1, max=50)),
                io.MultiType.Input(
                    io.String.Input("Expression", default="V0", multiline=False),
                    types=[io.String,MrmthParseTree],
                    tooltip="Expression to apply on weights",
                ),
                io.Combo.Input(
                    id="length_mismatch",
                    options=["do nothing","error","tile", "pad"],
                    display_name="on size mismatch",
                    default="error",
                    tooltip="How to handle mismatched audio shapes. tile: repeat shorter inputs; error: raise error on mismatch; pad: treat missing samples as zero."
                ),
                io.Int.Input(id="batching", default=0),
                io.Boolean.Input(
                    id="remember_stack",
                    default=False,
                    display_name="Remember stack across batch",
                    tooltip=(
                        "If enabled, stack is copied at output leading to changes being remembered during batch operations (node runs multiple times in sucession). If disabled each batch gets it's own copy of the stack."
                    ),
                ),
                io.Boolean.Input(
                    id="use_compute_device",
                    default=True,
                    display_name="Move tensors to GPU",
                    tooltip="Temporarily copies audio tensors to the compute device for math and moves the result back afterwards.",
                ),
                MrmthStack.Input(id="stack", tooltip="Access stack between nodes",optional=True)
            ],
            outputs=[
                io.Audio.Output(is_output_list=True),
                MrmthStack.Output(),
            ],
        )

    @classmethod
    def check_lazy_status(cls, Expression, V, F, length_mismatch="error",batching=0, remember_stack=False,use_compute_device=True,stack=None):
        return list(checkLazyNew(Expression,V,F,original_input_keys=True))


    @classmethod
    def execute(cls, V, F, Expression, length_mismatch="error",batching=0, remember_stack=False,use_compute_device=True, stack=None):
        # Identify all present audio inputs and their keys
        tensor_keys = [k for k, v in V.items() if v is not None and isinstance(v, dict) and "waveform" in v]
        if not tensor_keys:
             raise ValueError("At least one audio input is required.")
        stack = {} if stack is None else (stack if remember_stack else copy.deepcopy(stack))
        original_waveform = V[tensor_keys[0]]["waveform"]
        original_device = get_tensor_device(original_waveform)
        compute_device = comfy.model_management.get_torch_device() if use_compute_device else original_device
        working_V = move_to_device(V, compute_device) if compute_device is not None and compute_device != original_device else V
        waveforms = {k: working_V[k]["waveform"] for k in tensor_keys}
        sample_rates = {k + "sr": working_V[k].get("sample_rate", 44100) for k in tensor_keys}

        # Normalize all waveforms together
        normalized_waveforms = normalize_to_common_shape(*waveforms.values(), mode=length_mismatch)
        V_norm_waveforms = dict(zip(tensor_keys, normalized_waveforms))

        ref_waveform = normalized_waveforms[0]
        common_shape = ref_waveform.shape
        sample_rate = V[tensor_keys[0]].get("sample_rate", 44100)

        if(length_mismatch == "error"):
            for name in tensor_keys:
                if waveforms[name].shape != common_shape:
                     raise ValueError(f"Input '{name}' has shape ({waveforms[name].shape[0]}, {waveforms[name].shape[2]}), expected ({common_shape[0]}, {common_shape[2]}) to match input.")

        # Setup legacy variables a, b, c, d
        a_w = V_norm_waveforms.get("V0", make_zero_like(ref_waveform))
        b_w = V_norm_waveforms.get("V1", make_zero_like(a_w))
        c_w = V_norm_waveforms.get("V2", make_zero_like(a_w))
        d_w = V_norm_waveforms.get("V3", make_zero_like(a_w))

        # Ensure legacy are normalized
        a_w, b_w, c_w, d_w = normalize_to_common_shape(a_w, b_w, c_w, d_w, mode=length_mismatch)

        variables = {
            "a": a_w, "b": b_w, "c": c_w, "d": d_w,
            "w": F.get("F0", 0.0) if F.get("F0") is not None else 0.0,
            "x": F.get("F1", 0.0) if F.get("F1") is not None else 0.0,
            "y": F.get("F2", 0.0) if F.get("F2") is not None else 0.0,
            "z": F.get("F3", 0.0) if F.get("F3") is not None else 0.0,
            "B": getIndexTensorAlongDim(a_w, 0),
            "batch": getIndexTensorAlongDim(a_w, 0),
            "C": getIndexTensorAlongDim(a_w, 1),
            "channel": getIndexTensorAlongDim(a_w, 1),
            "N": float(a_w.shape[1]),
            "channel_count": float(a_w.shape[1]),
            "S": getIndexTensorAlongDim(a_w, 2),
            "sample": getIndexTensorAlongDim(a_w, 2),
            "T": float(a_w.shape[2]),
            "sample_count": float(a_w.shape[2]),
            "R": sample_rate,
            "sample_rate": sample_rate,
            "batch_count": float(a_w.shape[0]),
        } | generate_dim_variables(a_w) | V_norm_waveforms | sample_rates

        # Field names follow the current expression: V0_waveform is the normalized waveform.
        for key in tensor_keys:
            variables.update(get_metadata_variables(key, working_V[key]))
            variables[f"{key}_waveform"] = V_norm_waveforms[key]
            variables[f"{key}_sample_rate"] = sample_rates[f"{key}sr"]

        set_v_variables(variables, V_norm_waveforms)
        set_f_variables(variables, F)

        tree = None
        if isinstance(Expression,str):
            tree = parse_expr(Expression)
        else:
            tree = Expression
        visitor = UnifiedMathVisitor(variables, a_w.shape,a_w.device,state_storage=stack)
        result = visitor.visit(tree)
        result = as_tensor(result, a_w.shape)
        result = move_to_device(result, original_device)

        if batching and batching > 0:
            chunks = torch.split(result, batching, dim=0)
        else:
            chunks = [result]
        return ([{"waveform": c, "sample_rate": sample_rate} for c in chunks], stack)
