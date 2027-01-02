from .helper_functions import generate_dim_variables, parse_expr, as_tensor, set_f_variables, get_tensor_device, get_metadata_variables, LazyVariableDict, make_lazy, lazy_v_variables, needed_input_names, union_keys, const_f_variables, LEGACY_ALIASES
from .Parser.UnifiedMathVisitor import MathDict, ChangeTrackingDict, UnifiedMathVisitor
import comfy
import comfy.model_management
import comfy.model_patcher
import comfy.lora
import comfy.utils
import torch


def _patcher_metadata(obj):
    patcher = _get_model_patcher(obj) or obj
    fields = {}
    for name in ("model_options", "patches", "object_patches", "weight_wrapper_patches", "attachments"):
        value = getattr(patcher, name, None)
        if isinstance(value, dict):
            fields[name] = value
    return fields


def _get_model_patcher(obj):
    # A MODEL input *is* a ModelPatcher already - not something wrapping one.
    if isinstance(obj, comfy.model_patcher.ModelPatcher):
        return obj
    patcher = getattr(obj, "patcher", None)
    if patcher is None and hasattr(obj, "model"):
        patcher = getattr(obj.model, "patcher", None)
    return patcher


def get_effective_state_dict(obj):
    if hasattr(obj, "patcher") and hasattr(obj.patcher, "model_state_dict"):
        return obj.patcher.model_state_dict()
    if hasattr(obj, "model_state_dict"):
        return obj.model_state_dict()
    if hasattr(obj, "model") and hasattr(obj.model, "patcher") and hasattr(obj.model.patcher, "model_state_dict"):
        return obj.model.patcher.model_state_dict()
    if hasattr(obj, "model") and hasattr(obj.model, "model_state_dict"):
        return obj.model.model_state_dict()
    if hasattr(obj, "model") and hasattr(obj.model, "state_dict"):
        return obj.model.state_dict()
    if hasattr(obj, "state_dict"):
        return obj.state_dict()
    return None


def get_base_weight(obj, key):
    """True pre-patch weight for `key`, regardless of whether the patcher
    currently has this key's patches baked into the live model (`backup`
    holds the pristine value whenever that happened; `use_ejected` does not
    undo weight patches, only injections, so it can't be relied on here)."""
    patcher = _get_model_patcher(obj)
    if patcher is not None:
        backup = getattr(patcher, "backup", None)
        if backup is not None:
            bk = backup.get(key, None)
            if bk is not None:
                return bk.weight
        model = getattr(patcher, "model", None)
        if model is not None:
            try:
                weight, _, _ = comfy.model_patcher.get_key_weight(model, key)
                return weight
            except AttributeError:
                pass

    sd = get_effective_state_dict(obj)
    if sd is not None:
        return sd.get(key, None)
    return None


def get_patched_weight(obj, key, base_weight):
    """Fully patched weight for `key`, computed fresh from `base_weight` so
    the result never depends on whether the model happens to be baked
    in-place already (reusing an already-baked weight as input would
    double-apply patches whose strength_model != 1.0)."""
    if base_weight is None:
        return None
    patcher = _get_model_patcher(obj)
    if patcher is not None:
        patches = getattr(patcher, "patches", None)
        if patches is not None and key in patches:
            return comfy.lora.calculate_weight(patches[key], base_weight.clone(), key)
    return base_weight


def coerce_like(weight, reference, device=None):
    if isinstance(weight, torch.Tensor) and isinstance(reference, torch.Tensor):
        target_device = device if device is not None else reference.device
        if weight.device != target_device or weight.dtype != reference.dtype:
            return weight.to(device=target_device, dtype=reference.dtype)
    return weight


def patchers_of(V):
    """Map each provided VAE/CLIP wrapper to its ModelPatcher, which owns the weights."""
    return {name: value.patcher for name, value in V.items() if value is not None}


def mismatch_error(name, missing, total):
    shown = ", ".join(missing[:3])
    extra = f" (+{len(missing) - 3} more)" if len(missing) > 3 else ""
    return ValueError(f"{name} is missing {len(missing)} of {total} layers: {shown}{extra}. Set length_mismatch to 'pad' to zero-fill them or 'tile' to repeat its layers.")


def reference_keys(V, state_dicts, all_keys):
    """Layers of the model being patched, used when the layer set must not grow to the union."""
    ref_state = get_effective_state_dict(V.get("V0")) or next(iter(state_dicts.values()), None)
    if ref_state is None:
        return all_keys
    return [key for key in all_keys if key in ref_state]


def calculate_model_patches(Expr, V, F, stack, dict_mode, use_compute_device, length_mismatch="pad"):
    """Dispatch to the autogrow or dict-mode patcher, with a progress bar sized to V0."""
    ref_state = get_effective_state_dict(V.get("V0"))
    pbar = comfy.utils.ProgressBar(len(ref_state) if ref_state is not None else 0)
    calculate = calculate_patches_dict_mode if dict_mode else calculate_patches_autogrow
    return calculate(Expr, V=V, F=F, pbar=pbar, mapping=LEGACY_ALIASES, stack=stack, use_compute_device=use_compute_device, length_mismatch=length_mismatch)


def calculate_patches(Model, a, b=None, c=None, d=None, w=0.0, x=0.0, y=0.0, z=0.0, use_compute_device=False):
    """Legacy calculate_patches for backward compatibility."""
    return calculate_patches_autogrow(Model, V={"V0": a, "V1": b, "V2": c, "V3": d}, F={"F0": w, "F1": x, "F2": y, "F3": z}, pbar=None, mapping=LEGACY_ALIASES, use_compute_device=use_compute_device)

def calculate_patches_autogrow(Expr, V, F, pbar=None, mapping=None, stack=None, use_compute_device=False, length_mismatch="pad"):
    """
    Calculate patches for model-like objects (Model, VAE, CLIP) using Autogrow inputs.
    Iterates over the UNION of keys from all input models to support merging disjoint architectures/patches.

    In autogrow mode:
    - The expression is evaluated once PER KEY (per-layer iteration)
    - V0, V1, V2, V3 contain only the weight tensor for the current key (not all keys)
    - Expression must return a TENSOR (the patch for this key)
    - Returning a dict will raise an error; use dict_mode=True instead

    Performance note:
    - If expression applies the same operation to all keys (e.g., V0 *= 2), it will iterate
      through each key in Python, making it O(num_keys) in Python overhead
    - For efficiency with bulk operations on multiple keys, use dict_mode=True instead
    - dict_mode evaluates the expression once with V0 as a complete dict, allowing batch operations

    Args:
        Expr: The math expression string or parse tree.
        V: Dictionary of input models (Autogrow Input).
        F: Dictionary of input floats (Autogrow Float).
        mapping: Optional dict mapping legacy alias names to V keys (e.g. {"a": "V0"}).
        length_mismatch: How inputs with different layer counts are aligned: `pad` merges the union and
            zero-fills missing layers, `do nothing` keeps only the reference model's layers, `tile` repeats
            an input's own layers to cover the union, `error` fails before evaluating.
    """
    if V is None: V = {}
    if F is None: F = {}
    if mapping is None: mapping = {}

    needed_v_names = needed_input_names(Expr, V, F)

    models = [v for v in V.values() if v is not None]
    if not models:
        return {}

    # Collect all unique keys from all models, preserving order from first model
    all_keys_list = union_keys(get_effective_state_dict(m) or {} for m in models)

    tree = None
    if isinstance(Expr,str):
        tree = parse_expr(Expr)
    else:
        tree = Expr
    patches = {}
    original_device = None
    compute_device = comfy.model_management.get_torch_device() if use_compute_device else None
    needs_deltas = not (isinstance(Expr, str) and "_d" not in Expr)
    const_f_vars, const_f_alias_vars, mapping_items = const_f_variables(F, mapping)

    current_state_dicts = {}
    for v_name in needed_v_names:
        v_val = V.get(v_name)
        if v_val is None:
            continue
        current_sd = get_effective_state_dict(v_val)
        if current_sd is None:
            continue
        if original_device is None:
            original_device = get_tensor_device(current_sd)
        current_state_dicts[v_name] = current_sd

    if length_mismatch == "error":
        checked_keys = union_keys(current_state_dicts.values())
        for v_name, current_sd in current_state_dicts.items():
            missing = [key for key in checked_keys if key not in current_sd]
            if missing:
                raise mismatch_error(v_name, missing, len(checked_keys))

    if length_mismatch == "do nothing":
        all_keys_list = reference_keys(V, current_state_dicts, all_keys_list)

    tiled_keys = {v_name: list(sd.keys()) for v_name, sd in current_state_dicts.items()} if length_mismatch == "tile" else {}

    field_variables = {}
    for v_name in needed_v_names:
        v_val = V.get(v_name)
        if v_val is not None:
            field_variables.update(get_metadata_variables(v_name, _patcher_metadata(v_val)))

    layer_count = len(all_keys_list)

    for layer_idx, key in enumerate(all_keys_list):

        variables = LazyVariableDict(const_f_vars)
        # Also populate mapped aliases for F (w, x, y, z)
        variables.update(const_f_alias_vars)
        variables.update(field_variables)

        variables["L"] = float(layer_idx)
        variables["layer"] = float(layer_idx)
        variables["LC"] = float(layer_count)
        variables["layer_count"] = float(layer_count)
        variables["K"] = key
        variables["key"] = key

        # Inject weights for this key from V models
        valid_key = False
        ref_tensor = None
        present_weights = {}
        present_bases = {}

        for v_name in V.keys():
            current_sd = current_state_dicts.get(v_name)
            if current_sd is None:
                continue
            src_key = key
            if key not in current_sd and length_mismatch == "tile":
                own_keys = tiled_keys[v_name]
                src_key = own_keys[layer_idx % len(own_keys)]
            raw_tensor = current_sd.get(src_key, None)
            if raw_tensor is not None:
                v_val = V.get(v_name)
                base_tensor = get_base_weight(v_val, src_key) if v_val is not None else None
                if base_tensor is None:
                    base_tensor = raw_tensor
                base_tensor = coerce_like(base_tensor, raw_tensor, device=compute_device)
                patched_tensor = get_patched_weight(v_val, src_key, base_tensor) if v_val is not None else None
                if patched_tensor is None:
                    patched_tensor = raw_tensor
                patched_tensor = coerce_like(patched_tensor, raw_tensor, device=compute_device)
                present_weights[v_name] = patched_tensor
                if needs_deltas:
                    present_bases[v_name] = base_tensor
                if ref_tensor is None:
                    ref_tensor = patched_tensor
                valid_key = True

        if not valid_key:
            continue

        # Find reference shape
        if ref_tensor is None:
            continue # Should not happen if valid_key is true

        # Fill missing models with lazy values so V[n] keeps working
        for v_name in V.keys():
            if v_name in present_weights:
                w_tensor = present_weights[v_name]
                variables[v_name] = make_lazy(lambda wt=w_tensor: wt)
                if needs_deltas:
                    base_tensor = present_bases.get(v_name, w_tensor)
                    variables[f"{v_name}_d"] = make_lazy(lambda wt=w_tensor, bt=base_tensor: wt - bt)
            else:
                variables[v_name] = make_lazy(lambda rt=ref_tensor: torch.zeros_like(rt))
                if needs_deltas:
                    variables[f"{v_name}_d"] = make_lazy(lambda rt=ref_tensor: torch.zeros_like(rt))

        # Populate aliases for V (a, b, c, d)
        for alias, target in mapping_items:
            if target in variables:
                variables[alias] = variables[target]
            elif target in V:
                # V key exists in input dict but this specific layer key is missing
                variables[alias] = make_lazy(lambda rt=ref_tensor: torch.zeros_like(rt))
            else:
                # Target doesn't exist at all (e.g., V1 not provided)
                # Check if it's a V-key pattern and zero-fill
                if target.startswith("V") and target[1:].isdigit():
                    variables[alias] = make_lazy(lambda rt=ref_tensor: torch.zeros_like(rt))

        set_f_variables(variables, F)

        variables = variables | generate_dim_variables(ref_tensor)
        lazy_v_stack, lazy_v_count = lazy_v_variables(variables)
        variables["V"] = lazy_v_stack
        variables["Vcnt"] = lazy_v_count
        variables["V_count"] = lazy_v_count

        # Read V0 before visiting, since the expression may rebind it
        original_v0 = variables.get("V0")

        visitor = UnifiedMathVisitor(variables, ref_tensor.shape,state_storage=stack)
        res = visitor.visit(tree)

        # In autogrow mode, expression must return a single tensor (patch for this key)
        # If a dict is returned, that's an error - use dict_mode instead
        if isinstance(res, dict) and not isinstance(res, torch.Tensor):
            raise ValueError("Autogrow mode expects tensor output, got dict. Use dict_mode=True for dict output.")

        res = as_tensor(res, ref_tensor.shape)

        # Extract original for this specific key
        original = None
        if original_v0 is not None:
            if isinstance(original_v0, torch.Tensor):
                original = original_v0
            elif isinstance(original_v0, dict):
                # Should not happen in autogrow mode - V0 is always a tensor
                original = original_v0.get(key)

        if original is None:
            original = torch.zeros_like(res)

        diff = res - original

        # Clean up: don't store zero patches
        if not torch.all(diff == 0):
            patches[key] = (diff,)

        if pbar is not None:
            pbar.update(1)

    if compute_device is not None and original_device is not None and original_device != compute_device:
        patches = {
            key: ((value[0].to(device=original_device),) if isinstance(value, tuple) and value and torch.is_tensor(value[0]) else value)
            for key, value in patches.items()
        }

    return patches


def calculate_patches_dict_mode(Expr, V, F, pbar=None, mapping=None, stack=None, use_compute_device=False, length_mismatch="pad"):
    """
    Calculate patches for model-like objects (Model, VAE, CLIP) using Dictionary mode.
    Evaluates the expression once for all keys simultaneously.

    In dict_mode:
    - The expression is evaluated ONCE (not per-key)
    - V0, V1, V2, V3 are MathDict objects containing all weights across all keys
    - Expression can modify individual keys: V0[key] *= 2
    - Expression can apply bulk operations: V0 *= 2
    - Expression must return a DICT/MATHDICT with exactly the same keys as the input models
    - The returned dict must preserve the original key structure (cannot add/remove keys)

    Performance:
    - More efficient than autogrow_mode for bulk operations since evaluation is done once
    - Suitable for complex transformations that need access to all keys simultaneously

    Args:
        Expr: The math expression string or parse tree.
        V: Dictionary of input models (Dict Mode Input).
        F: Dictionary of input floats (Dict Mode Float).
        mapping: Optional dict mapping legacy alias names to V keys.
        length_mismatch: How inputs with different layer counts are aligned: `pad` merges the union and
            zero-fills missing layers, `do nothing` keeps only the reference model's layers, `tile` repeats
            an input's own layers to cover the union, `error` fails before evaluating.
    """
    if V is None:
        V = {}
    if F is None:
        F = {}
    if mapping is None:
        mapping = {}

    needed_v_names = needed_input_names(Expr, V, F, needs_v0=True)

    models = [value for value in V.values() if value is not None]
    if not models:
        return {}

    all_keys = union_keys(get_effective_state_dict(model) or {} for model in models)

    tree = parse_expr(Expr) if isinstance(Expr, str) else Expr
    compute_device = comfy.model_management.get_torch_device() if use_compute_device else None
    original_device = None
    state_dicts = {}
    for name in needed_v_names:
        value = V.get(name)
        if value is None:
            continue
        state_dict = get_effective_state_dict(value)
        if state_dict is None:
            continue
        if original_device is None:
            original_device = get_tensor_device(state_dict)
        state_dicts[name] = state_dict

    if not state_dicts:
        return {}

    all_keys = [key for key in all_keys if any(key in state_dict for state_dict in state_dicts.values())]

    if length_mismatch == "error":
        for name, state_dict in state_dicts.items():
            missing = [key for key in all_keys if key not in state_dict]
            if missing:
                raise mismatch_error(name, missing, len(all_keys))

    if length_mismatch == "do nothing":
        all_keys = reference_keys(V, state_dicts, all_keys)

    tiled_keys = {name: list(sd.keys()) for name, sd in state_dicts.items()} if length_mismatch == "tile" else {}

    # Mirrors calculate_patches_autogrow's needs_deltas: a plain substring
    # check on the expression text, since checkLazyNew's returned variable
    # names never carry "_d" suffixes (only bare V{n}/alias names), so a
    # membership test against needed_vars can never match here.
    needs_deltas = not (isinstance(Expr, str) and "_d" not in Expr)
    delta_names = set(needed_v_names) if needs_deltas else set()
    weights = {name: {} for name in needed_v_names}
    bases = {name: {} for name in delta_names}
    references = {}

    for key_index, key in enumerate(all_keys):
        for name in needed_v_names:
            state_dict = state_dicts.get(name)
            if state_dict is None:
                continue
            src_key = key
            if key not in state_dict and length_mismatch == "tile":
                own_keys = tiled_keys[name]
                src_key = own_keys[key_index % len(own_keys)]
            raw_weight = state_dict.get(src_key)
            if raw_weight is None:
                continue
            model = V[name]
            base_weight = get_base_weight(model, src_key)
            if base_weight is None:
                base_weight = raw_weight
            base_weight = coerce_like(base_weight, raw_weight, device=compute_device)
            patched_weight = get_patched_weight(model, src_key, base_weight)
            if patched_weight is None:
                patched_weight = raw_weight
            patched_weight = coerce_like(patched_weight, raw_weight, device=compute_device)
            weights[name][key] = patched_weight
            if name in delta_names:
                bases[name][key] = base_weight
            if key not in references:
                references[key] = patched_weight

    if not references:
        return {}

    def weight_dict(name):
        values = {key: weights[name].get(key, torch.zeros_like(references[key])) for key in all_keys}
        if name == "V0":
            return ChangeTrackingDict(values)
        return MathDict(values)

    variables = LazyVariableDict({name: value if value is not None else 0.0 for name, value in F.items()})
    for alias, target in mapping.items():
        if target in F:
            variables[alias] = F[target] if F[target] is not None else 0.0

    for name in needed_v_names:
        variables[name] = weight_dict(name)
        if V.get(name) is not None:
            variables.update(get_metadata_variables(name, _patcher_metadata(V[name])))

    for alias, target in mapping.items():
        if target in variables:
            variables[alias] = variables[target]

    for name in delta_names:
        def make_delta_dict(name=name):
            return MathDict({
                key: weights[name][key] - bases[name][key] if key in weights[name] else torch.zeros_like(references[key])
                for key in all_keys
            })

        make_delta_dict.is_lazy_var = True
        variables[f"{name}_d"] = make_delta_dict

    visitor_device = compute_device if compute_device is not None else next(iter(references.values())).device
    # Snapshot V0's entries BEFORE visiting, since the expression may reassign them
    v0_dict = variables.get("V0", MathDict({key: torch.zeros_like(reference) for key, reference in references.items()}))
    originals = dict(v0_dict)
    result = UnifiedMathVisitor(variables, device=visitor_device, state_storage=stack).visit(tree)
    if not isinstance(result, (MathDict, dict)):
        if isinstance(result, (float, int)):
            result = MathDict({key: torch.full_like(reference, result) for key, reference in references.items()})
        else:
            raise ValueError("Dictionary mode expressions must return a dictionary")

    if tuple(result) != tuple(all_keys):
        raise ValueError("Dictionary mode expressions must preserve all model keys")

    patches = {}

    # Optimization: if result is a ChangeTrackingDict, only process changed keys
    changed_keys_set = None
    if isinstance(result, ChangeTrackingDict):
        changed_keys_set = result.get_changed_keys()
        keys_to_process = changed_keys_set
    else:
        # Fallback: process all keys
        keys_to_process = all_keys

    for key in keys_to_process:
        value = result.get(key)
        if value is None:
            # Key was removed or doesn't exist
            if pbar is not None:
                pbar.update(1)
            continue

        if not torch.is_tensor(value):
            value = torch.full_like(references[key], value)

        diff = value - originals[key]
        if not torch.all(diff == 0):
            patches[key] = (diff,)

        if pbar is not None:
            pbar.update(1)

    if compute_device is not None and original_device is not None and original_device != compute_device:
        patches = {key: (value[0].to(device=original_device),) for key, value in patches.items()}
    return patches
