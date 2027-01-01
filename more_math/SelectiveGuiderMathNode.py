import copy
import torch
import comfy.model_patcher
from comfy_api.latest import io
import comfy.hooks
import logging
import comfy.patcher_extension

from .Parser.UnifiedMathVisitor import UnifiedMathVisitor
from .helper_functions import checkLazyNew, generate_dim_variables, parse_expr, as_tensor
from .Stack import MrmthStack
from .ParseTree import MrmthParseTree


class SelectiveGuiderMathNode(io.ComfyNode):
    """
    Enables math expressions on activations hooked from inside a Guider's model.

    hook_target and layer_x/all_layers select which blocks are hooked; the
    expression sees the activation as inp and returns the replacement.
    """

    @classmethod
    def define_schema(cls) -> io.Schema:
        return io.Schema(
            node_id="mrmth_ag_SelectiveGuiderMathNode",
            description="Enables math expressions on activations hooked from inside a Guider's model.",
            category="More math/math",
            display_name="Selective guider math",
            inputs=[
                io.Guider.Input("V"),
                io.Autogrow.Input(
                    id="F",
                    template=io.Autogrow.TemplatePrefix(
                        io.Float.Input("float", default=0.0, optional=True, lazy=True, force_input=True),
                        prefix="F",
                        min=1,
                        max=50,
                    ),
                ),
                io.MultiType.Input(
                    io.String.Input("Expression", default="print([layer, layer_key, hook_kind, cond_side, activations_shape]); inp", multiline=False),
                    types=[io.String, MrmthParseTree],
                ),
                io.Int.Input("layer_x", default=0, min=-999, max=999),
                io.Boolean.Input("all_layers", default=False, display_name="All layers"),
                io.Combo.Input(
                    "hook_target",
                    options=["all", "dit_block", "unet_block", "input_block", "input_block_after_skip", "output_block", "middle_patch", "middle_block", "post_input", "noise_refiner", "attn_input", "attn_q", "attn_k", "attn_v", "attn1", "attn2", "double_block_attn", "single_block_attn", "model_begin", "model_end"],
                    default="all"
                ),
                MrmthStack.Input(id="stack", tooltip="Access stack between nodes", optional=True),
                io.Boolean.Input(id="remember_stack", default=False, display_name="Remember stack across batch"),
                io.Boolean.Input(id="debug_hooks", default=False, display_name="Debug hook logs"),
            ],
            outputs=[io.Guider.Output(), MrmthStack.Output()],
        )

    @classmethod
    def check_lazy_status(
        cls,
        V,
        F,
        Expression,
        layer_x=0,
        hook_target="all",
        remember_stack=False,
        debug_hooks=False,
        stack=None,
        all_layers=False,
    ):
        return list(checkLazyNew(Expression, {}, F, original_input_keys=True))

    @classmethod
    def execute(
        cls,
        V,
        F,
        Expression,
        layer_x=0,
        hook_target="all",
        remember_stack=False,
        debug_hooks=False,
        stack=None,
        all_layers=False,
    ):
        if V is None or not hasattr(V, "model_options"):
            raise ValueError("Vstupní guider musí mít model_options.")

        stack = {} if stack is None else (stack if remember_stack else copy.deepcopy(stack))
        tree = parse_expr(Expression) if isinstance(Expression, str) else Expression

        hit_flags = {
            "attn1": False,
            "attn2": False,
            "double_block_attn": False,
            "single_block_attn": False,
            "dit": False,
            "attn_unknown": False,
            "unet": False,
        }

        def dbg(msg: str):
            if debug_hooks:
                logging.warning(f"[SelectiveGuiderMathNode] {msg}")

        def resolve_attn_kind(transformer_options: dict, q: torch.Tensor | None = None, k: torch.Tensor | None = None, v: torch.Tensor | None = None) -> str:
            # Flux / MM-DiT
            btype = transformer_options.get("block_type", None)
            if btype == "double":
                return "double_block_attn"
            if btype == "single":
                return "single_block_attn"

            raw = transformer_options.get(
                "attn_name",
                transformer_options.get(
                    "attn_type",
                    transformer_options.get(
                        "block_attn",
                        transformer_options.get("transformer_index", None),
                    ),
                ),
            )

            blk = transformer_options.get("block", None)
            if isinstance(blk, (tuple, list)) and len(blk) > 0:
                blk_name = str(blk[0]).lower()
                if "self" in blk_name or "attn1" in blk_name:
                    return "attn1"
                if "cross" in blk_name or "attn2" in blk_name:
                    return "attn2"

            if isinstance(raw, str):
                r = raw.lower()
                if r in ("attn1", "self", "self_attn", "self_attention", "self_attn_1"):
                    return "attn1"
                if r in ("attn2", "cross", "cross_attn", "cross_attention", "self_attn_2"):
                    return "attn2"

            if isinstance(raw, (int, float)):
                if int(raw) == 0:
                    return "attn1"
                if int(raw) == 1:
                    return "attn2"

            # Bezpečný fallback podle délek tokenů (funguje i pro FLOW self-attn)
            if isinstance(q, torch.Tensor) and isinstance(k, torch.Tensor):
                if q.ndim >= 2 and k.ndim >= 2:
                    q_tokens = int(q.shape[-2])
                    k_tokens = int(k.shape[-2])
                    if q_tokens == k_tokens:
                        return "attn1"
                    return "attn2"

            return "attn_unknown"

        def resolve_total_blocks(stage: str, transformer_options: dict | None = None) -> int | None:
            if transformer_options is not None:
                total = transformer_options.get("total_blocks", None)
                if total is not None:
                    return int(total)

            patcher = getattr(V, "model_patcher", None)
            if patcher is None or not hasattr(patcher, "get_model_object"):
                return None
            try:
                diffusion_model = patcher.get_model_object("diffusion_model")
            except AttributeError:
                return None

            if stage in ("input", "output"):
                blocks = getattr(diffusion_model, f"{stage}_blocks", None)
                return len(blocks) if blocks is not None else None
            if stage == "middle":
                return 1 if getattr(diffusion_model, "middle_block", None) is not None else 0
            if stage == "time_emb":
                return 1

            block_type = (transformer_options or {}).get("block_type", stage)
            if block_type in ("double", "double_block"):
                names = ("double_layers", "double_blocks", "blocks", "transformer_blocks")
            elif block_type in ("single", "single_block"):
                names = ("single_layers", "single_blocks")
            elif block_type == "block":
                names = ("blocks", "transformer_blocks", "double_layers", "single_layers")
            elif block_type == "noise_refiner":
                names = ("noise_refiner",)
            else:
                names = ()
            for name in names:
                blocks = getattr(diffusion_model, name, None)
                if blocks is not None:
                    return len(blocks)
            return None

        def resolve_x(total_blocks: int | None, stage: str, topts: dict) -> int:
            x = int(layer_x)
            if x >= 0:
                if total_blocks is not None:
                    if total_blocks <= 0:
                        return -1
                    return x if x < total_blocks else -1
                return x

            if total_blocks is None:
                total_blocks = resolve_total_blocks(stage, topts)
            if total_blocks is not None:
                if total_blocks <= 0:
                    return -1
                x = total_blocks + x
                if x < 0 or x >= total_blocks:
                    return -1
            return x

        def match_index(idx: int, total_blocks: int | None, stage: str, topts: dict, hook_kind: str) -> bool:
            if idx < 0:
                return False
            if all_layers:
                return True
            x = resolve_x(total_blocks, stage, topts)
            return idx == x

        def target_indices(block_type: str):
            stage = {
                "double_block": "double",
                "single_block": "single",
                "block": "block",
            }[block_type]
            topts = {"block_type": stage}
            if all_layers:
                total_blocks = resolve_total_blocks("dit", topts)
                return list(range(total_blocks)) if total_blocks is not None else []
            target = resolve_x(None, "dit", topts)
            return [target] if target >= 0 else []

        def side_from_cond_or_uncond(cond_or_uncond):
            if isinstance(cond_or_uncond, (list, tuple)) and len(cond_or_uncond) > 0:
                vals = list(cond_or_uncond)
                uniq = set(vals)
                if len(uniq) == 1:
                    idx = int(vals[0])
                    if idx == 0:
                        return ("positive", 0)
                    if idx == 1:
                        return ("negative", 1)
                return ("mixed", -1)
            return ("unknown", -1)

        def run_expr(inp: torch.Tensor, extra_vars: dict | None = None) -> torch.Tensor:
            # v run_expr(...) rozšiř výchozí proměnné:
            variables = {
                "inp": inp,
                "sample": inp,
                "hook_kind": "unknown",
                "hook_domain": "unknown",
                "attn_kind": "none",
                "attn_mode": "unknown",
                "transformer_index": -1.0,
                "is_dit": 0.0,
                "is_unet_block": 0.0,
                "is_time_emb": 0.0,
                "is_attn1": 0.0,
                "is_attn2": 0.0,
                "is_self_attention": 0.0,
                "is_cross_attention": 0.0,
                "has_context": 0.0,
                "block_name": "",
                "layer_key": "",
                "layer_id": -1.0,
                "layer": -1.0,
                "i": -1.0,
                "total_blocks": -1.0,
                "has_qkv": 0.0,
                "q": inp,
                "k": inp,
                "v": inp,
                "attention_mask": None,
                "heads": 0.0,
                "dim_head": 0.0,
                "query_tokens": -1.0,
                "context_tokens": -1.0,
                "value_tokens": -1.0,
                "activations_shape": [],
                "stream_name": "unknown",
                "activation_rank": -1.0,
                "activation_b": -1.0,
                "activation_c": -1.0,
                "activation_t": -1.0,
                "activation_h": -1.0,
                "activation_w": -1.0,
                "cond_side": "unknown",
                "cond_index": -1.0,
                "is_positive": 0.0,
                "is_negative": 0.0,
                "is_attn1_hook": 0.0,
                "is_attn2_hook": 0.0,
                "is_double_block_attn_hook": 0.0,
                "is_single_block_attn_hook": 0.0,
                "attention_relation": "unknown",
            } | generate_dim_variables(inp)

            if extra_vars:
                variables.update(extra_vars)

            for kf, vf in F.items():
                variables[kf] = vf if vf is not None else 0.0

            act_shape = variables.get("activations_shape", [])
            if isinstance(act_shape, (list, tuple)):
                variables["activation_rank"] = float(len(act_shape))
                if len(act_shape) >= 1:
                    variables["activation_b"] = float(act_shape[0])
                if len(act_shape) >= 2:
                    variables["activation_c"] = float(act_shape[1])
                if len(act_shape) == 4:
                    variables["activation_h"] = float(act_shape[2])
                    variables["activation_w"] = float(act_shape[3])
                elif len(act_shape) >= 5:
                    variables["activation_t"] = float(act_shape[2])
                    variables["activation_h"] = float(act_shape[3])
                    variables["activation_w"] = float(act_shape[4])

            qv = variables.get("q", inp)
            kv = variables.get("k", inp)
            vv = variables.get("v", inp)

            if variables.get("attn_kind") == "attn1":
                variables["is_attn1_hook"] = 1.0
            elif variables.get("attn_kind") == "attn2":
                variables["is_attn2_hook"] = 1.0
            elif variables.get("attn_kind") == "double_block_attn":
                variables["is_double_block_attn_hook"] = 1.0
            elif variables.get("attn_kind") == "single_block_attn":
                variables["is_single_block_attn_hook"] = 1.0

            if hasattr(qv, "shape") and len(qv.shape) >= 2:
                variables["query_tokens"] = float(qv.shape[-2])
            if hasattr(kv, "shape") and len(kv.shape) >= 2:
                variables["context_tokens"] = float(kv.shape[-2])
                variables["has_context"] = 1.0
            if hasattr(vv, "shape") and len(vv.shape) >= 2:
                variables["value_tokens"] = float(vv.shape[-2])

            qt = variables["query_tokens"]
            kt = variables["context_tokens"]

            if variables["has_context"] == 1.0 and qt > 0 and kt > 0:
                if qt != kt:
                    variables["is_cross_attention"] = 1.0
                    variables["is_self_attention"] = 0.0
                    variables["attention_relation"] = "cross"
                else:
                    variables["is_cross_attention"] = 0.0
                    variables["is_self_attention"] = 1.0
                    variables["attention_relation"] = "self"
            else:
                variables["is_cross_attention"] = 0.0
                variables["is_self_attention"] = 0.0
                variables["attention_relation"] = "unknown"

            visitor = UnifiedMathVisitor(variables, inp.shape, inp.device, state_storage=stack)
            out = visitor.visit(tree)
            # preserve dtype/device (float8-safe vs float16 promotion side effects)
            return as_tensor(out, inp.shape).to(device=inp.device, dtype=inp.dtype)

        def register_dit(patched_dict, forced_side=None):
            topts = patched_dict["transformer_options"]

            def make_dit_wrap(block_type, target_idx):
                def dit_wrap(args, extra_args):
                    transformer_options = args.get("transformer_options") or {}
                    idx = int(transformer_options.get("block_index", target_idx))
                    if idx != target_idx:
                        return extra_args["original_block"](args)

                    count_options = dict(transformer_options)
                    count_options.setdefault("block_type", {
                        "double_block": "double",
                        "single_block": "single",
                        "block": "block",
                    }[block_type])
                    total_blocks = resolve_total_blocks("dit", count_options)
                    if not hit_flags["dit"]:
                        dbg(f"DIT HIT idx={idx} total={total_blocks}")
                        hit_flags["dit"] = True
                    btype = transformer_options.get("block_type", block_type)
                    co = transformer_options.get("cond_or_uncond", None)
                    auto_side, auto_idx = side_from_cond_or_uncond(co)
                    side = forced_side if forced_side is not None else auto_side
                    idx_side = 0 if side == "positive" else (1 if side == "negative" else auto_idx)

                    out = extra_args["original_block"](args)
                    out_key = next(
                        (key for key in ("img", "vid", "x", "hidden_states")
                         if isinstance(out, dict) and isinstance(out.get(key), torch.Tensor)),
                        None,
                    )
                    activations = out[out_key] if out_key is not None else out
                    meta = {
                        "hook_kind": "dit_block",
                        "hook_domain": "diffusion",
                        "attn_kind": "none",
                        "is_dit": 1.0,
                        "is_attn1": 0.0,
                        "is_attn2": 0.0,
                        "layer_id": float(idx),
                        "layer": float(idx),
                        "i": float(idx),
                        "total_blocks": float(total_blocks) if total_blocks is not None else -1.0,
                        "block_name": btype,
                        "layer_key": f"dit.{btype}.{idx}",
                        "has_qkv": 0.0,
                        "cond_side": side,
                        "cond_index": float(idx_side),
                        "is_positive": 1.0 if side == "positive" else 0.0,
                        "is_negative": 1.0 if side == "negative" else 0.0,
                        "activations_shape": tensor_shape(activations),
                    }

                    if out_key is not None:
                        out2 = dict(out)
                        out2[out_key] = run_expr(activations, meta)
                        return out2
                    if isinstance(out, torch.Tensor):
                        return run_expr(out, meta)
                    return out

                return dit_wrap

            patches_replace = topts.get("patches_replace", {}).copy()
            dit_map = patches_replace.get("dit", {}).copy()
            registered_any = False
            for block_type in ("double_block", "single_block", "block"):
                indices = target_indices(block_type)
                registered_any = registered_any or bool(indices)
                for li in indices:
                    dit_map[(block_type, li)] = make_dit_wrap(block_type, li)
            if all_layers and hook_target == "dit_block" and not registered_any:
                raise ValueError("Cannot register all DiT block hooks because the block count is unavailable.")
            patches_replace["dit"] = dit_map
            topts["patches_replace"] = patches_replace
            patched_dict["transformer_options"] = topts

        def register_attn(patched_dict, forced_side=None):
            topts = patched_dict["transformer_options"].copy()

            def attn_override(original_attn, q, k, v, heads, mask=None, **kwargs):
                if mask is not None:
                    kwargs["mask"] = mask
                transformer_options = kwargs.get("transformer_options", {})
                attn_kind = resolve_attn_kind(transformer_options, q=q, k=k, v=v)

                blk = transformer_options.get("block", None)
                btype = str(transformer_options.get("block_type", "unknown"))
                bindex = int(transformer_options.get("block_index", -1))

                if isinstance(blk, (tuple, list)) and len(blk) >= 2:
                    stage = str(blk[0])
                    layer_id = int(blk[1])
                else:
                    stage = btype if btype != "unknown" else str(transformer_options.get("model_type", "unknown")).lower()
                    layer_id = bindex

                t_index_raw = transformer_options.get("transformer_index", None)
                t_index = int(t_index_raw) if isinstance(t_index_raw, (int, float)) else layer_id

                if hook_target != "all" and hook_target in ("attn1", "attn2", "double_block_attn", "single_block_attn"):
                    if hook_target != attn_kind:
                        return original_attn(q, k, v, heads, **kwargs)

                idx = layer_id
                total_blocks = None

                if not match_index(idx, total_blocks, stage, transformer_options, attn_kind):
                    return original_attn(q, k, v, heads, **kwargs)

                co = transformer_options.get("cond_or_uncond", None)
                auto_side, auto_idx = side_from_cond_or_uncond(co)
                side = forced_side if forced_side is not None else auto_side

                if not hit_flags.get(attn_kind, False):
                    dbg(f"{attn_kind.upper()} HIT stage={stage} layer_id={layer_id} side={side}")
                    hit_flags[attn_kind] = True

                act_shape = transformer_options.get("activations_shape", [])
                if not isinstance(act_shape, (list, tuple)):
                    act_shape = []

                meta = {
                    "hook_kind": attn_kind,
                    "hook_domain": "attention",
                    "attn_kind": attn_kind,
                    "transformer_index": float(t_index),
                    "is_dit": 0.0,
                    "is_attn1": 1.0 if attn_kind == "attn1" else 0.0,
                    "is_attn2": 1.0 if attn_kind == "attn2" else 0.0,
                    "block_name": stage,
                    "layer_id": float(layer_id),
                    "layer": float(layer_id),
                    "i": float(layer_id),
                    "total_blocks": -1.0,
                    "has_qkv": 1.0,
                    "q": q,
                    "k": k,
                    "v": v,
                    "attention_mask": kwargs.get("mask"),
                    "heads": float(heads),
                    "dim_head": float(q.shape[-1] // heads) if heads > 0 else 0.0,  # <- oprava
                    "layer_key": f"{stage}.{layer_id}.{attn_kind}.{t_index}",
                    "cond_side": side,
                    "cond_index": float(0 if side == "positive" else (1 if side == "negative" else auto_idx)),
                    "is_positive": 1.0 if side == "positive" else 0.0,
                    "is_negative": 1.0 if side == "negative" else 0.0,
                } | {
                    "activations_shape": list(act_shape),
                    "activation_b": float(act_shape[0]) if len(act_shape) > 0 else -1.0,
                    "activation_c": float(act_shape[1]) if len(act_shape) > 1 else -1.0,
                    "activation_h": float(act_shape[2]) if len(act_shape) > 2 else -1.0,
                    "activation_w": float(act_shape[3]) if len(act_shape) > 3 else -1.0,
                }

                input_targets = {
                    "attn_input": ("q", "k", "v"),
                    "attn_q": ("q",),
                    "attn_k": ("k",),
                    "attn_v": ("v",),
                }
                selected_inputs = ("q", "k", "v") if hook_target == "all" else input_targets.get(hook_target, ())
                if selected_inputs:
                    input_meta = meta | {"hook_domain": "attention_input"}
                    for name in selected_inputs:
                        input_meta["hook_kind"] = "attn_input" if hook_target in ("all", "attn_input") else f"attn_{name}"
                        input_meta["layer_key"] = f"{stage}.{layer_id}.{input_meta['hook_kind']}.{t_index}"
                        if name == "q":
                            q = run_expr(q, input_meta)
                        elif name == "k":
                            k = run_expr(k, input_meta)
                        else:
                            v = run_expr(v, input_meta)
                    meta.update({"q": q, "k": k, "v": v})

                if hook_target not in ("all", "attn1", "attn2", "double_block_attn", "single_block_attn"):
                    return original_attn(q, k, v, heads, **kwargs)

                out = original_attn(q, k, v, heads, **kwargs)
                return run_expr(out, meta)

            topts["optimized_attention_override"] = attn_override
            patched_dict["transformer_options"] = topts
            return patched_dict

        def register_unet_blocks(patched_dict, forced_side=None):
            topts = patched_dict["transformer_options"].copy()
            patches = topts.get("patches", {}).copy()

            def _parse_block(transformer_options: dict, fallback_stage: str):
                blk = transformer_options.get("block", None)
                if isinstance(blk, (tuple, list)) and len(blk) >= 2:
                    return str(blk[0]), int(blk[1])
                return fallback_stage, int(transformer_options.get("block_index", -1))

            def _apply_block_expr(t: torch.Tensor, transformer_options: dict, stage: str, idx: int, hook_kind: str):
                if not match_index(idx, None, stage, transformer_options, "unet_block"):
                    return t

                co = transformer_options.get("cond_or_uncond", None)
                auto_side, auto_idx = side_from_cond_or_uncond(co)
                side = forced_side if forced_side is not None else auto_side
                idx_side = 0 if side == "positive" else (1 if side == "negative" else auto_idx)

                if not hit_flags["unet"]:
                    dbg(f"BLOCK HIT hook={hook_kind} stage={stage} layer_id={idx} side={side}")
                    hit_flags["unet"] = True

                meta = {
                    "hook_kind": hook_kind,
                    "hook_domain": "diffusion",
                    "attn_kind": "none",
                    "is_dit": 0.0,
                    "is_unet_block": 1.0,
                    "is_time_emb": 1.0 if stage == "time_emb" else 0.0,
                    "is_attn1": 0.0,
                    "is_attn2": 0.0,
                    "block_name": stage,
                    "layer_id": float(idx),
                    "layer": float(idx),
                    "i": float(idx),
                    "total_blocks": -1.0,
                    "has_qkv": 0.0,
                    "layer_key": f"unet.{hook_kind}.{stage}.{idx}",
                    "cond_side": side,
                    "cond_index": float(idx_side),
                    "is_positive": 1.0 if side == "positive" else 0.0,
                    "is_negative": 1.0 if side == "negative" else 0.0,
                    "activations_shape": tensor_shape(t),
                }

                return run_expr(t, meta)

            def input_block_patch(h, transformer_options):
                stage, idx = _parse_block(transformer_options, "input")
                return _apply_block_expr(h, transformer_options, stage, idx, "input_block")

            def input_block_after_skip_patch(h, transformer_options):
                stage, idx = _parse_block(transformer_options, "input_after_skip")
                return _apply_block_expr(h, transformer_options, stage, idx, "input_block_after_skip")

            def output_block_patch(h, hsp, transformer_options):
                stage, idx = _parse_block(transformer_options, "output")
                h2 = _apply_block_expr(h, transformer_options, stage, idx, "output_block")
                return h2, hsp

            def middle_patch(h, transformer_options):
                stage, idx = _parse_block(transformer_options, "middle")
                return _apply_block_expr(h, transformer_options, stage, idx, "middle_patch")

            def middle_block_after_patch(patch_args):
                h = _apply_block_expr(patch_args["h"], patch_args["transformer_options"], "middle", 0, "middle_block")
                return {**patch_args, "h": h}

            def emb_patch(emb, model_channels, transformer_options):
                # začátek timestep pipeline
                return _apply_block_expr(emb, transformer_options, "time_emb", 0, "unet_block")

            def post_input_patch(patch_args):
                topts = patch_args["transformer_options"]
                if not match_index(0, 1, "post_input", topts, "post_input"):
                    return patch_args

                co = topts.get("cond_or_uncond", None)
                auto_side, auto_idx = side_from_cond_or_uncond(co)
                side = forced_side if forced_side is not None else auto_side
                result = dict(patch_args)
                for stream_name in ("img", "txt"):
                    stream = patch_args.get(stream_name)
                    if not isinstance(stream, torch.Tensor):
                        continue
                    meta = {
                        "hook_kind": "post_input",
                        "hook_domain": "diffusion",
                        "attn_kind": "none",
                        "block_name": "post_input",
                        "stream_name": stream_name,
                        "layer_id": 0.0,
                        "layer": 0.0,
                        "i": 0.0,
                        "total_blocks": 1.0,
                        "has_qkv": 0.0,
                        "layer_key": f"post_input.{stream_name}",
                        "cond_side": side,
                        "cond_index": float(0 if side == "positive" else (1 if side == "negative" else auto_idx)),
                        "is_positive": 1.0 if side == "positive" else 0.0,
                        "is_negative": 1.0 if side == "negative" else 0.0,
                        "activations_shape": tensor_shape(stream),
                    }
                    result[stream_name] = run_expr(stream, meta)
                return result

            if hook_target in ("all", "unet_block", "input_block"):
                patches["input_block_patch"] = list(patches.get("input_block_patch", [])) + [input_block_patch]
            if hook_target in ("all", "input_block_after_skip"):
                patches["input_block_patch_after_skip"] = list(patches.get("input_block_patch_after_skip", [])) + [input_block_after_skip_patch]
            if hook_target in ("all", "unet_block", "output_block"):
                patches["output_block_patch"] = list(patches.get("output_block_patch", [])) + [output_block_patch]
            if hook_target in ("all", "unet_block", "middle_patch"):
                patches["middle_patch"] = list(patches.get("middle_patch", [])) + [middle_patch]
            if hook_target in ("all", "unet_block"):
                patches["emb_patch"] = list(patches.get("emb_patch", [])) + [emb_patch]
            if hook_target in ("all", "unet_block", "middle_block"):
                patches["middle_block_after_patch"] = list(patches.get("middle_block_after_patch", [])) + [middle_block_after_patch]
            if hook_target in ("all", "post_input"):
                patches["post_input"] = list(patches.get("post_input", [])) + [post_input_patch]

            topts["patches"] = patches
            patched_dict["transformer_options"] = topts
            return patched_dict

        def register_noise_refiner(patched_dict, forced_side=None):
            topts = patched_dict["transformer_options"].copy()
            patches = topts.get("patches", {}).copy()

            def noise_refiner_patch(patch_args):
                transformer_options = patch_args["transformer_options"]
                idx = int(patch_args["block_index"])
                count_options = dict(transformer_options)
                count_options["block_type"] = "noise_refiner"
                count_options.pop("total_blocks", None)
                total_blocks = resolve_total_blocks("noise_refiner", count_options)
                if not match_index(idx, total_blocks, "noise_refiner", count_options, "noise_refiner"):
                    return patch_args

                co = transformer_options.get("cond_or_uncond", None)
                auto_side, auto_idx = side_from_cond_or_uncond(co)
                side = forced_side if forced_side is not None else auto_side
                img = patch_args["img"]
                meta = {
                    "hook_kind": "noise_refiner",
                    "hook_domain": "diffusion",
                    "attn_kind": "none",
                    "block_name": "noise_refiner",
                    "layer_id": float(idx),
                    "layer": float(idx),
                    "i": float(idx),
                    "total_blocks": float(total_blocks) if total_blocks is not None else -1.0,
                    "has_qkv": 0.0,
                    "layer_key": f"noise_refiner.{idx}",
                    "cond_side": side,
                    "cond_index": float(0 if side == "positive" else (1 if side == "negative" else auto_idx)),
                    "is_positive": 1.0 if side == "positive" else 0.0,
                    "is_negative": 1.0 if side == "negative" else 0.0,
                    "activations_shape": tensor_shape(img),
                    "img": img,
                    "img_input": patch_args["img_input"],
                    "txt": patch_args["txt"],
                    "pe": patch_args["pe"],
                    "vec": patch_args["vec"],
                    "x": patch_args["x"],
                }
                result = dict(patch_args)
                result["img"] = run_expr(img, meta)
                return result

            patches["noise_refiner"] = list(patches.get("noise_refiner", [])) + [noise_refiner_patch]
            topts["patches"] = patches
            patched_dict["transformer_options"] = topts
            return patched_dict

        def register_model_edges(patched_dict, forced_side=None):
            topts = patched_dict["transformer_options"].copy()
            wrappers = topts.get("wrappers", {}).copy()
            wtype = comfy.patcher_extension.WrappersMP.DIFFUSION_MODEL
            bucket = wrappers.get(wtype, {}).copy()
            key = "mrmth_model_edges"

            def model_edges_wrapper(executor, x, *args, **kwargs):
                if hook_target in ("all", "model_begin"):
                    pre_meta = {
                        "hook_kind": "model_begin",
                        "hook_domain": "diffusion",
                        "attn_kind": "none",
                        "block_name": "model",
                        "layer_id": -1.0,
                        "layer": -1.0,
                        "i": -1.0,
                        "total_blocks": -1.0,
                        "has_qkv": 0.0,
                        "layer_key": "model.begin",
                        "activations_shape": tensor_shape(x),
                    }
                    xin = run_expr(x, pre_meta) if isinstance(x, torch.Tensor) else x
                else:
                    xin = x

                out = executor(xin, *args, **kwargs)

                if isinstance(out, torch.Tensor) and hook_target in ("all", "model_end"):
                    post_meta = {
                        "hook_kind": "model_end",
                        "hook_domain": "diffusion",
                        "attn_kind": "none",
                        "block_name": "model",
                        "layer_id": -1.0,
                        "layer": -1.0,
                        "i": -1.0,
                        "total_blocks": -1.0,
                        "has_qkv": 0.0,
                        "layer_key": "model.end",
                        "activations_shape": tensor_shape(out),
                    }
                    return run_expr(out, post_meta)
                return out

            bucket[key] = list(bucket.get(key, [])) + [model_edges_wrapper]
            wrappers[wtype] = bucket
            topts["wrappers"] = wrappers
            patched_dict["transformer_options"] = topts
            return patched_dict

        def build_transformers_for_side(side_label=None):
            p = {"transformer_options": {}}
            if hook_target in ("all", "dit_block"):
                register_dit(p, forced_side=side_label)
            if hook_target in ("all", "unet_block", "input_block", "input_block_after_skip", "output_block", "middle_patch", "middle_block", "post_input"):
                p = register_unet_blocks(p, forced_side=side_label)
            if hook_target in ("all", "attn_input", "attn_q", "attn_k", "attn_v", "attn1", "attn2", "double_block_attn", "single_block_attn"):
                p = register_attn(p, forced_side=side_label) 
            if hook_target in ("all", "noise_refiner"):
                p = register_noise_refiner(p, forced_side=side_label)
            if hook_target in ("all", "model_begin", "model_end"):
                p = register_model_edges(p, forced_side=side_label)
            return p["transformer_options"]

        def attach_side_hook(side_name: str):
            if not hasattr(V, "original_conds") or side_name not in V.original_conds:
                return
            tdict = build_transformers_for_side(side_name)
            hook = comfy.hooks.TransformerOptionsHook(
                transformers_dict=tdict,
                hook_scope=comfy.hooks.EnumHookScope.HookedOnly,
            )
            hg = comfy.hooks.HookGroup()
            hg.add(hook)

            new_conds = []
            for c in V.original_conds[side_name]:
                cc = c.copy()
                old = cc.get("hooks", None)
                cc["hooks"] = comfy.hooks.HookGroup.combine_all_hooks([old, hg])
                new_conds.append(cc)
            V.original_conds[side_name] = new_conds

        # po parse_expr(...)

        if hasattr(V, "original_conds"):
            def make_shallow_cond_copy(conds_dict):
                new_dict = {}
                for k, v_list in conds_dict.items():
                    # Kondice obvykle obsahují fragmentová pole (slovníky nebo listy)
                    new_dict[k] = [item.copy() if hasattr(item, "copy") else copy.copy(item) for item in v_list]
                return new_dict

            if not hasattr(V, "_mrmth_base_original_conds"):
                V._mrmth_base_original_conds = make_shallow_cond_copy(V.original_conds)
            else:
                V.original_conds = make_shallow_cond_copy(V._mrmth_base_original_conds)

        if hasattr(V, "original_conds"):
            attach_side_hook("positive")
            attach_side_hook("negative")
            dbg(f"has original_conds: {list(V.original_conds.keys())}")
            for side in ("positive", "negative"):
                if side in V.original_conds:
                    cnt = sum(1 for c in V.original_conds[side] if c.get("hooks", None) is not None)
                    dbg(f"side={side} conds_with_hooks={cnt}/{len(V.original_conds[side])}")
        else:
            patched = comfy.model_patcher.create_model_options_clone(V.model_options)
            patched.setdefault("transformer_options", {})
            if hook_target in ("all", "dit_block"):
                register_dit(patched, forced_side=None)
            if hook_target in ("all", "unet_block", "input_block", "input_block_after_skip", "output_block", "middle_patch", "middle_block", "post_input"):
                patched = register_unet_blocks(patched, forced_side=None)
            if hook_target in ("all", "attn_input", "attn_q", "attn_k", "attn_v", "attn1", "attn2", "double_block_attn", "single_block_attn"):
                patched = register_attn(patched, forced_side=None)
            if hook_target in ("all", "noise_refiner"):
                patched = register_noise_refiner(patched, forced_side=None)
            if hook_target in ("all", "model_begin", "model_end"):
                patched = register_model_edges(patched, forced_side=None)
            V.model_options = patched

        if debug_hooks and hasattr(V, "model_patcher") and V.model_patcher is not None and not getattr(V, "_mrmth_debug_callbacks_added", False):
            def _on_register_all_hook_patches(model_patcher, hooks, target_dict, model_options, registered):
                reg_len = len(registered) if registered is not None else 0
                in_len = len(hooks) if hooks is not None else 0
                tr_count = len(registered.get_type(comfy.hooks.EnumHookType.TransformerOptions)) if registered is not None else 0
                dbg(f"REGISTER hooks_in={in_len} registered={reg_len} transformer_registered={tr_count}")
                if model_options is not None:
                    rh = model_options.get("registered_hooks", None)
                    dbg(f"model_options.registered_hooks={'set' if rh is not None else 'None'}")

            def _on_apply_hooks(model_patcher, hooks):
                dbg(f"APPLY hooks_len={len(hooks) if hooks is not None else 0}")

            V.model_patcher.add_callback_with_key(
                comfy.patcher_extension.CallbacksMP.ON_REGISTER_ALL_HOOK_PATCHES,
                "mrmth_selective_debug",
                _on_register_all_hook_patches,
            )
            V.model_patcher.add_callback_with_key(
                comfy.patcher_extension.CallbacksMP.ON_APPLY_HOOKS,
                "mrmth_selective_debug",
                _on_apply_hooks,
            )
            V._mrmth_debug_callbacks_added = True

        stack = stack if remember_stack else copy.deepcopy(stack)
        return (V, stack)

def tensor_shape(x):
    return list(x.shape) if isinstance(x, torch.Tensor) else []