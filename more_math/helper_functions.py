import functools

from antlr4.error.ErrorListener import ErrorListener
from antlr4 import InputStream, CommonTokenStream
from antlr4.atn.PredictionMode import PredictionMode
from antlr4.error.ErrorStrategy import BailErrorStrategy, DefaultErrorStrategy
from antlr4.error.Errors import ParseCancellationException

import torch

from .Parser.antlr_router import get_antlr_modules
from .Parser.tree_optimization import optimize_tree
MathExprLexer, MathExprParser, _ = get_antlr_modules()

import re


STFT_WINDOWS = {"bartlett": torch.bartlett_window, "blackman": torch.blackman_window, "hamming": torch.hamming_window, "hann": torch.hann_window, "kaiser": torch.kaiser_window}

# Single-letter names kept working for workflows written before the Autogrow inputs existed.
LEGACY_ALIASES = {"a": "V0", "b": "V1", "c": "V2", "d": "V3", "w": "F0", "x": "F1", "y": "F2", "z": "F3"}


class LazyVariableDict(dict):
    def __getitem__(self, key):
        val = super().__getitem__(key)
        if callable(val) and getattr(val, "is_lazy_var", False):
            val = val()
            self[key] = val
        return val

    def get(self, key, default=None):
        try:
            return self[key]
        except KeyError:
            return default

    def copy(self):
        return LazyVariableDict(self)

    def __or__(self, other):
        res = self.copy()
        res.update(other)
        return res

    def __ror__(self, other):
        res = LazyVariableDict(other)
        res.update(self)
        return res

    def __ior__(self, other):
        self.update(other)
        return self


def make_lazy(value_fn):
    """Wrap a zero-argument callable so LazyVariableDict resolves it only when the variable is read."""
    def lazy_eval():
        return value_fn()
    lazy_eval.is_lazy_var = True
    return lazy_eval


class ThrowingErrorListener(ErrorListener):
    """Error listener that raises ValueError on syntax errors."""

    def syntaxError(self, recognizer, offendingSymbol, line, column, msg, e):
        raise ValueError(f"Syntax error in expression at line {line}, col {column}: {msg}")


def as_tensor(value, shape):
    if getattr(value, "is_nested", False):
        return value
    if isinstance(value, torch.Tensor):
        # Pass tensors through unchanged; the expression defines the output shape.
        return value.contiguous()
    if isinstance(value, (float, int)):
        value = (value,)
        return torch.broadcast_to(torch.Tensor(value).to(dtype=torch.float32), shape).contiguous()
    if isinstance(value, (list, tuple)) and value and isinstance(value[0], torch.Tensor):
        # Keep lists of tensors as-is (e.g. intentionally returning a list of latents).
        return value
    return torch.cat(value)


# check_lazy_status and execute both parse the same expression; trees are only read, so they can be shared.
@functools.lru_cache(maxsize=64)
def parse_expr(expr: str):
    """Parse and optimize an expression; cached trees and their optimization plans are shared."""
    input_stream = InputStream(expr)
    lexer = MathExprLexer(input_stream)
    lexer.removeErrorListeners()
    lexer.addErrorListener(ThrowingErrorListener())
    stream = CommonTokenStream(lexer)
    parser = MathExprParser(stream)
    # SLL prediction is orders of magnitude faster and gives the same tree for valid input;
    # only fall back to full LL (with proper error messages) when it bails out.
    parser._interp.predictionMode = PredictionMode.SLL
    parser.removeErrorListeners()
    parser._errHandler = BailErrorStrategy()
    try:
        return optimize_tree(parser.start())
    except ParseCancellationException:
        stream.seek(0)
        parser.reset()
        parser._interp.predictionMode = PredictionMode.LL
        parser._errHandler = DefaultErrorStrategy()
        parser.addErrorListener(ThrowingErrorListener())
        return optimize_tree(parser.start())


def getIndexTensorAlongDim(tensor, dim):
    """Create a tensor of indices along a dimension, broadcasted to full shape."""
    shape = tensor.shape
    values = torch.arange(shape[dim], dtype=torch.float32, device=tensor.device)
    view_shape = [1] * len(shape)
    view_shape[dim] = shape[dim]
    values = values.view(*view_shape)
    return values.expand(*shape)


def commonLazy(expr, a, b=None, c=None, d=None, w=0.0, x=0.0, y=0.0, z=0.0):
    """Determine which lazy inputs are needed based on expression variables."""
    variables = {"a": a, "b": b, "c": c, "d": d, "w": w, "x": x, "y": y, "z": z}
    need_eval = []
    input_stream = InputStream(expr)
    lexer = MathExprLexer(input_stream)
    stream = CommonTokenStream(lexer)
    stream.fill()
    for token in filter(lambda t: t.type == MathExprParser.VARIABLE, stream.tokens):
        if token.text in variables and variables[token.text] is None:
            need_eval.append(token.text)
    return need_eval


def generate_dim_variables(tensor: torch.Tensor):
    """Generate index and size tensors for each dimension of the input tensor."""
    variables = {}
    for dim, size in enumerate(tensor.shape):
        variables[f"D{dim}"] = getIndexTensorAlongDim(tensor, dim)
        variables[f"S{dim}"] = float(size)  # Scalar size, not tensor
    return variables


def prepare_inputs(a, b, c, d):
    """
    Ensures optional inputs b, c, d are zero-initialized like a if None.
    Returns the prepared (a, b, c, d).
    """
    b = b if b is not None else make_zero_like(a)
    c = c if c is not None else make_zero_like(a)
    d = d if d is not None else make_zero_like(a)
    return a, b, c, d


def make_zero_like(ref):
    """
    Create a zero-initialized version of the reference object, maintaining its structure.
    Handles Conditioning, Audio, Latent, VideoComponents, and Tensors.
    """
    if ref is None:
        return None

    # raw torch tensor
    if torch.is_tensor(ref):
        return torch.zeros_like(ref)

    # Conditioning: list of tuples [(tensor, dict)]
    if isinstance(ref, list) and len(ref) > 0 and isinstance(ref[0], (list, tuple)) and len(ref[0]) >= 2:
        zeroed_cond = []
        for entry in ref:
            ref_tensor = entry[0]
            ref_dict = entry[1]
            if torch.is_tensor(ref_tensor):
                new_dict = ref_dict.copy()
                if "pooled_output" in new_dict and torch.is_tensor(new_dict["pooled_output"]):
                    new_dict["pooled_output"] = torch.zeros_like(new_dict["pooled_output"])
                zeroed_cond.append((torch.zeros_like(ref_tensor), new_dict))
        return zeroed_cond

    # Audio or Latent: dict
    if isinstance(ref, dict):
        if "waveform" in ref:  # Audio
            return {"waveform": make_zero_like(ref["waveform"]), "sample_rate": ref["sample_rate"]}
        if "samples" in ref:  # Latent
            return {"samples": make_zero_like(ref["samples"])}

    # NestedTensor
    if getattr(ref, "is_nested", False):
        from comfy.nested_tensor import NestedTensor
        return NestedTensor([torch.zeros_like(t) for t in ref.tensors])

    # VideoComponents or other objects with images/audio attributes
    if hasattr(ref, "images") and hasattr(ref, "audio"):
        # Dynamically create same type (e.g. VideoComponents)
        return type(ref)(
            images=torch.zeros_like(ref.images),
            audio={"waveform": torch.zeros_like(ref.audio["waveform"]), "sample_rate": ref.audio["sample_rate"]},
            frame_rate=ref.frame_rate,
            metadata=None,
        )

    return None


def get_tensor_device(value):
    if torch.is_tensor(value):
        return value.device
    if getattr(value, "is_nested", False):
        for tensor in value.tensors:
            if torch.is_tensor(tensor):
                return tensor.device
    if isinstance(value, dict):
        for item in value.values():
            device = get_tensor_device(item)
            if device is not None:
                return device
    if isinstance(value, (list, tuple)):
        for item in value:
            device = get_tensor_device(item)
            if device is not None:
                return device
    return None


def move_to_device(value, device):
    if value is None or device is None:
        return value

    if torch.is_tensor(value):
        return value.to(device=device)

    if getattr(value, "is_nested", False):
        from comfy.nested_tensor import NestedTensor

        return NestedTensor([move_to_device(t, device) for t in value.tensors])

    if isinstance(value, dict):
        return {k: move_to_device(v, device) for k, v in value.items()}

    if isinstance(value, list):
        return [move_to_device(v, device) for v in value]

    if isinstance(value, tuple):
        return tuple(move_to_device(v, device) for v in value)

    if hasattr(value, "images") and hasattr(value, "audio"):
        return type(value)(
            images=move_to_device(value.images, device),
            audio=move_to_device(value.audio, device),
            frame_rate=getattr(value, "frame_rate", None),
            metadata=getattr(value, "metadata", None),
        )

    return value


def normalize_to_common_shape(*tensors, mode="pad"):
    """
    Normalize multiple tensors to a common shape.
    - mode="pad": Pad with zeros to the max shape.
    - mode="tile": Tile to match (or exceed) dimensions, then truncate excess.
    Any other mode ("error", "do nothing") returns the inputs unchanged.
    """
    if mode not in ("pad", "tile"):
        return tensors
    valid_tensors = [t for t in tensors if torch.is_tensor(t)]
    if len(valid_tensors) <= 1:
        return tensors

    # Check if all shapes are already the same
    if all(t.shape == valid_tensors[0].shape for t in valid_tensors[1:]):
        return tensors

    # Determine common shape
    target_ndim = max(t.ndim for t in valid_tensors)
    max_shape = [0] * target_ndim

    for t in valid_tensors:
        for i in range(t.ndim):
            # Align from trailing dimensions
            max_shape[-(i + 1)] = max(max_shape[-(i + 1)], t.shape[-(i + 1)])

    target_shape = tuple(max_shape)

    def normalize_one(t, shape):
        if t.shape == shape:
            return t.contiguous()

        # Match ndim first
        curr_t = t
        while curr_t.ndim < len(shape):
            curr_t = curr_t.unsqueeze(0)

        if mode == "tile":
            # Calculate required repeats for each dimension
            repeats = []
            for s1, s2 in zip(curr_t.shape, shape):
                if s1 == 0:  # Handle zero-sized tensors
                    return curr_t
                # Ceiling division to ensure coverage
                repeat_times = (s2 + s1 - 1) // s1
                repeats.append(repeat_times)

            # Repeat and truncate
            curr_t = curr_t.repeat(repeats)
            slices = tuple(slice(0, s2) for s2 in shape)
            return curr_t[slices].contiguous()

        # Fallback to padding if not tile mode
        out = torch.zeros(shape, dtype=curr_t.dtype, device=curr_t.device)
        slices = tuple(slice(0, d) for d in curr_t.shape)
        out[slices] = curr_t
        return out.contiguous()

    result = []
    for t in tensors:
        if torch.is_tensor(t):
            result.append(normalize_one(t, target_shape))
        else:
            result.append(t)
    return tuple(result)

def get_v_variable(v_norm_dict):
    """
    Collects V0, V1, ... from the dict (ignoring NestedTensor component keys
    like V0_0, V1_1), and returns them as a list and count.
    NestedTensor entries are represented as a list of their components so that
    V[idx][comp] indexing works as expected.
    """
    base_keys = sorted(
        [k for k in v_norm_dict.keys() if re.fullmatch(r"V\d+", k)],
        key=lambda x: int(x[1:])
    )
    listt = []
    for k in base_keys:
        val = v_norm_dict[k]
        if getattr(val, "is_nested", False):
            listt.append(list(val.tensors))
        else:
            listt.append(val)
    return listt, len(listt)

def get_f_variable(f_dict):
    """
    Collects F0, F1, ... from the dict, stacks them into an F 1D tensor,
    and returns (F_stacked, F_count).
    """
    sorted_keys = sorted([k for k in f_dict.keys() if k.startswith("F")], key=lambda x: int(x[1:]))
    ordered_values = []

    for k in sorted_keys:
        val = f_dict[k]
        if torch.is_tensor(val):
            ordered_values.append(float(val.flatten()[0]) if val.numel() > 0 else 0.0)
        elif isinstance(val, (int, float)):
            ordered_values.append(float(val))
        else:
            ordered_values.append(0.0)

    if not ordered_values:
        return None, 0
    return torch.tensor(ordered_values), len(ordered_values)

def set_v_variables(variables, v_dict):
    """Add the V list variable and its count to the expression variables."""
    v_stacked, v_cnt = get_v_variable(v_dict)
    variables["V"] = v_stacked
    variables["Vcnt"] = float(v_cnt)
    variables["V_count"] = float(v_cnt)

def set_f_variables(variables, f_dict):
    """Add the F0..Fn inputs, the stacked F list variable, and its count to the expression variables."""
    for name, value in f_dict.items():
        variables[name] = value if value is not None else 0.0
    f_stacked, f_cnt = get_f_variable(f_dict)
    if f_stacked is not None:
        variables["F"] = f_stacked
        variables["Fcnt"] = float(f_cnt)
        variables["F_count"] = float(f_cnt)

def get_field_variables(input_name, fields):
    """Expose mapping fields with valid variable names as inputName_field variables."""
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", input_name) or not isinstance(fields, dict):
        return {}

    return {
        f"{input_name}_{name}": value
        for name, value in fields.items()
        if isinstance(name, str) and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name)
    }


def get_metadata_variables(input_name, metadata):
    """Expose `input_name_metadata` plus an `input_name_field` variable for each metadata field.

    `input_name_metadata` is the whole mapping, even when the input has a field named
    `metadata`; that field stays reachable as `input_name_metadata["metadata"]`.
    """
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", input_name) or not isinstance(metadata, dict):
        return {}

    return get_field_variables(input_name, metadata) | {f"{input_name}_metadata": metadata}

def first_input(V, kind):
    """Return the first provided input, raising the node's usual error when none is connected."""
    for value in V.values():
        if value is not None:
            return value
    raise ValueError(f"At least one input {kind} is required.")

def lazy_v_variables(variables):
    """Lazy V / V_count pair that resolves the V inputs of `variables` on first read."""
    cache = [None]

    def resolve():
        if cache[0] is None:
            cache[0] = get_v_variable(variables)
        return cache[0]

    lazy_v_stack = make_lazy(lambda: resolve()[0])
    lazy_v_count = make_lazy(lambda: float(resolve()[1]))
    return lazy_v_stack, lazy_v_count

def _collect_vars_from_node( node, needed_vars, assigned_vars, shadowed_vars):
    """Recursively collect variable reads from an AST node"""
    if node is None:
        return

    node_type = type(node).__name__

    # Found a variable read
    if node_type == 'VariableExpContext':
        var_name = node.VARIABLE().getText()
        # Skip if shadowed
        if var_name in shadowed_vars:
            return
        if var_name not in assigned_vars:
            needed_vars.add(var_name)
        return

    # Function bodies are scanned by checkLazyNew with their parameters shadowed
    if node_type == 'FunctionDefContext':
        return

    # Compound (x += ...) and indexed (x[i] = ...) assignments read their target
    if node_type == 'VarDefContext':
        assignment = node.assignmentOperator().getText()
        if node.destructureTarget() is None and (node.LBRACKET() or assignment != '='):
            var_name = node.VARIABLE().getText()
            if var_name not in shadowed_vars and var_name not in assigned_vars:
                needed_vars.add(var_name)

    # Recursively visit children
    for i in range(node.getChildCount()):
        _collect_vars_from_node(node.getChild(i), needed_vars, assigned_vars, shadowed_vars)

def checkLazyNew(Expression, V, F, original_input_keys=False):
    def group_inputs(inputs):
        if isinstance(inputs, tuple) and len(inputs) == 2 and isinstance(inputs[1], str):
            inputs = inputs[0]
        return inputs if isinstance(inputs, dict) else {}

    tree = None
    parser = None
    if isinstance(Expression,str):
        tree = parse_expr(Expression)
        parser = tree.parser
    else:
        tree = Expression
        parser = tree.parser

    assigned_vars = set()
    needed_vars = set()

    # Process all top-level statements
    for child in tree.children:
        if not hasattr(child, 'getRuleIndex'):
            continue

        rule_name = parser.ruleNames[child.getRuleIndex()] if child.getRuleIndex() < len(parser.ruleNames) else None

        # Process function definitions: scan the body for reads, ignoring parameters
        if rule_name == 'funcDef':
            func_params = set()
            if child.paramList():
                for param in child.paramList().VARIABLE():
                    func_params.add(param.getText())

            _collect_vars_from_node(child.block() or child.expr(), needed_vars, assigned_vars, func_params)

        # Top-level assignments
        elif rule_name == 'varDef':
            _collect_vars_from_node(child, needed_vars, assigned_vars, set())
            if child.destructureTarget():
                assigned_vars.update(node.getText() for node in child.destructureTarget().variableList().VARIABLE())
            else:
                assigned_vars.add(child.VARIABLE().getText())

        # Track other top-level statements
        else:
            _collect_vars_from_node(child, needed_vars, assigned_vars, set())

    # Normalize variable names through aliases
    needed = set()
    for var in needed_vars:
        norm = LEGACY_ALIASES.get(var, var)
        if var == "V":
            needed.update(group_inputs(V).keys())
        if var == "F":
            needed.update(group_inputs(F).keys())
        # Handle NestedTensor component variables like V1_0 or F2_3 by mapping back to V1/F2
        comp_match = re.fullmatch(r"([VF]\d+)_(\d+)", norm)
        field_match = re.fullmatch(r"([VF]\d+)_([A-Za-z_][A-Za-z0-9_]*)", norm)
        if comp_match:
            needed.add(comp_match.group(1))
        elif re.fullmatch(r"[VF][0-9]+", norm):
            needed.add(norm)
        elif field_match:
            needed.add(field_match.group(1))
        elif norm.endswith("_d"):
            # Delta references through legacy aliases still require their underlying input.
            delta_base = LEGACY_ALIASES.get(norm[:-2], norm[:-2])
            if re.fullmatch(r"[VF][0-9]+", delta_base):
                needed.add(delta_base)

    if original_input_keys:
        input_keys = {}
        for inputs in (V, F):
            for name, value in group_inputs(inputs).items():
                if isinstance(value, tuple) and len(value) == 2 and isinstance(value[1], str):
                    input_keys[name] = value[1]
        needed = {input_keys.get(name, name) for name in needed}

    return needed


def needed_input_names(Expression, V, F, needs_v0=False):
    """The V input names an expression reads, or every connected input when it reads none.

    Dict mode also always needs V0, which supplies the output key structure.
    """
    needed_vars = checkLazyNew(Expression, V, F)
    names = [name for name in V if name in needed_vars]
    if needs_v0 and "V0" in V and "V0" not in names:
        names.append("V0")
    if not names:
        names = [name for name, value in V.items() if value is not None]
    return names


def union_keys(sources):
    """Keys of every source mapping, in first-seen order."""
    keys = []
    seen = set()
    for source in sources:
        for key in source:
            if key not in seen:
                seen.add(key)
                keys.append(key)
    return keys


def const_f_variables(F, mapping):
    """Pre-computed F values, their legacy aliases, and the alias pairs to fill in per key."""
    const_f_vars = {k: val if val is not None else 0.0 for k, val in F.items()}
    const_f_alias_vars = {
        alias: (F[target] if F[target] is not None else 0.0)
        for alias, target in mapping.items()
        if target in F
    }
    return const_f_vars, const_f_alias_vars, tuple(mapping.items())