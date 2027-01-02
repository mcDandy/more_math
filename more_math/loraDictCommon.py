from .helper_functions import generate_dim_variables, parse_expr, as_tensor, set_f_variables, get_tensor_device, get_metadata_variables, move_to_device, LazyVariableDict, make_lazy, lazy_v_variables, needed_input_names, union_keys, const_f_variables, first_input, LEGACY_ALIASES
from .Parser.UnifiedMathVisitor import MathDict, UnifiedMathVisitor
import comfy.model_management
import comfy.utils
import torch
from collections.abc import Mapping


def calculate_lora_patches(Expr, V, F, stack, dict_mode, use_compute_device):
    """Dispatch to the autogrow or dict-mode LoRA calculation, with a progress bar sized to V0."""
    pbar = comfy.utils.ProgressBar(len(first_input(V, "LoRA")))
    calculate = calculate_lora_dict_dict_mode if dict_mode else calculate_lora_dict_autogrow
    return calculate(Expr, V=V, F=F, pbar=pbar, mapping=LEGACY_ALIASES, stack=stack, use_compute_device=use_compute_device)


def calculate_lora_dict_autogrow(Expr, V, F, pbar=None, mapping=None, stack=None, use_compute_device=False):

    """
    Calculate a new LORA_MODEL dict[str, Tensor] from math expressions applied
    over the UNION of keys from all input LoRA dicts, using Autogrow inputs.

    Unlike calculate_patches_autogrow (Model/VAE/CLIP), there is no
    ModelPatcher/backup involved here - a LORA_MODEL is just raw tensors
    (lora_up.weight, lora_down.weight, alpha, diff, ...). So V{n} is simply
    that tensor as-is (zero-filled when a given key is missing from that
    input), and there is no V{n}_d - these tensors already *are* deltas.
    """
    if V is None: V = {}
    if F is None: F = {}
    if mapping is None: mapping = {}

    needed_v_names = needed_input_names(Expr, V, F)

    if not any(V.get(v_name) is not None for v_name in needed_v_names):
        return {}

    # Collect all unique keys from all inputs, preserving order from first input
    all_keys_list = union_keys(d for d in V.values() if d is not None)

    tree = parse_expr(Expr) if isinstance(Expr, str) else Expr

    original_device = None
    compute_device = comfy.model_management.get_torch_device() if use_compute_device else None

    const_f_vars, const_f_alias_vars, mapping_items = const_f_variables(F, mapping)

    input_dicts = {}
    for v_name in needed_v_names:
        d = V.get(v_name)
        if d is None:
            continue
        if original_device is None:
            original_device = get_tensor_device(d)
        if compute_device is not None and original_device is not None and compute_device != original_device:
            d = move_to_device(d, compute_device)
        input_dicts[v_name] = d

    field_variables = {}
    for v_name, d in input_dicts.items():
        field_variables.update(get_metadata_variables(v_name, d))

    layer_count = len(all_keys_list)

    result = {}

    for layer_idx, key in enumerate(all_keys_list):
        variables = LazyVariableDict(const_f_vars)
        variables.update(const_f_alias_vars)
        variables.update(field_variables)

        variables["L"] = float(layer_idx)
        variables["layer"] = float(layer_idx)
        variables["LC"] = float(layer_count)
        variables["layer_count"] = float(layer_count)
        variables["K"] = key
        variables["key"] = key

        ref_tensor = None
        present = {}
        for v_name in V.keys():
            d = input_dicts.get(v_name)
            if d is None:
                continue
            t = d.get(key, None)
            if t is not None:
                present[v_name] = t
                if ref_tensor is None:
                    ref_tensor = t

        if ref_tensor is None:
            continue

        for v_name in V.keys():
            if v_name in present:
                t = present[v_name]
                variables[v_name] = make_lazy(lambda t=t: t)
            else:
                variables[v_name] = make_lazy(lambda rt=ref_tensor: torch.zeros_like(rt))

        # Populate aliases for V (a, b, c, d)
        for alias, target in mapping_items:
            if target in variables:
                variables[alias] = variables[target]
            elif target.startswith("V") and target[1:].isdigit():
                variables[alias] = make_lazy(lambda rt=ref_tensor: torch.zeros_like(rt))

        set_f_variables(variables, F)

        variables = variables | generate_dim_variables(ref_tensor)
        lazy_v_stack, lazy_v_count = lazy_v_variables(variables)
        variables["V"] = lazy_v_stack
        variables["Vcnt"] = lazy_v_count
        variables["V_count"] = lazy_v_count

        visitor = UnifiedMathVisitor(variables, ref_tensor.shape, state_storage=stack)
        res = visitor.visit(tree)
        res = as_tensor(res, ref_tensor.shape)

        if compute_device is not None and original_device is not None and original_device != compute_device:
            res = res.to(device=original_device)

        result[key] = res

        if pbar is not None:
            pbar.update(1)

    return result


def calculate_lora_dict_dict_mode(Expr, V, F, pbar=None, mapping=None, stack=None, use_compute_device=False):
    if V is None:
        V = {}
    if F is None:
        F = {}
    if mapping is None:
        mapping = {}

    needed_v_names = needed_input_names(Expr, V, F, needs_v0=True)

    input_dicts = {name: V[name] for name in needed_v_names if V.get(name) is not None}
    if not input_dicts:
        return {}

    all_keys = union_keys(input_dicts.values())

    compute_device = comfy.model_management.get_torch_device() if use_compute_device else None
    original_device = get_tensor_device(next(iter(input_dicts.values())))
    if compute_device is not None and original_device is not None and compute_device != original_device:
        input_dicts = {name: move_to_device(value, compute_device) for name, value in input_dicts.items()}

    references = {}
    for key in all_keys:
        for value in input_dicts.values():
            tensor = value.get(key)
            if tensor is not None:
                references[key] = tensor
                break

    def weight_dict(name):
        value = input_dicts.get(name, {})
        return MathDict({key: value.get(key, torch.zeros_like(references[key])) for key in all_keys})

    variables = LazyVariableDict({name: value if value is not None else 0.0 for name, value in F.items()})
    for alias, target in mapping.items():
        if target in F:
            variables[alias] = F[target] if F[target] is not None else 0.0
    for name in needed_v_names:
        variables[name] = weight_dict(name)
        if name in input_dicts:
            variables.update(get_metadata_variables(name, input_dicts[name]))
    for alias, target in mapping.items():
        if target in variables:
            variables[alias] = variables[target]

    visitor_device = compute_device if compute_device is not None else next(iter(references.values())).device
    result = UnifiedMathVisitor(variables, device=visitor_device, state_storage=stack).visit(parse_expr(Expr) if isinstance(Expr, str) else Expr)
    if not isinstance(result, Mapping):
        if isinstance(result, (float, int)):
            result = MathDict({key: torch.full_like(reference, result) for key, reference in references.items()})
        else:
            raise ValueError("Dictionary mode expressions must return a dictionary")
    if tuple(result) != tuple(all_keys):
        raise ValueError("Dictionary mode expressions must preserve all LoRA keys")

    normalized_result = {}
    for key, value in result.items():
        if not torch.is_tensor(value):
            value = torch.full_like(references[key], value)
        if compute_device is not None and original_device is not None and original_device != compute_device:
            value = value.to(device=original_device)
        normalized_result[key] = value
    result = normalized_result
    if pbar is not None:
        pbar.update(len(result))
    return result
