from inspect import cleandoc
import torch

from .helper_functions import parse_expr, get_v_variable, get_f_variable, checkLazyNew
from .Parser.UnifiedMathVisitor import UnifiedMathVisitor

from comfy_api.latest import io
from .Stack import MrmthStack
from .ParseTree import MrmthParseTree
import copy


class IntMathNode(io.ComfyNode):
    """
    This node enables the use of math expressions on Int values.

    Inputs:
        V: Autogrow int inputs (V0, V1, ...)
        F: Autogrow float inputs (F0, F1, ...)
        FloatFunc: String, describing math expression.
    """

    @classmethod
    def define_schema(cls) -> io.Schema:
        return io.Schema(
            node_id="mrmth_ag_IntMathNode",
            description="Enables math expressions on Int values with autogrow support.",
            category="More math/math",
            display_name="Int math",
            inputs=[
                io.Autogrow.Input(
                    id="V",
                    template=io.Autogrow.TemplatePrefix(
                        io.Int.Input("values"), prefix="V", min=1, max=50
                    ),
                ),
                io.Autogrow.Input(
                    id="F",
                    template=io.Autogrow.TemplatePrefix(
                        io.Float.Input("float", default=0.0, optional=True, lazy=True, force_input=True), prefix="F", min=1, max=50
                    ),
                ),
                io.MultiType.Input(
                    io.String.Input("FloatFunc", default="V0", multiline=False),
                    types=[io.String, MrmthParseTree],
                    tooltip="Expression to use on inputs",
                ),
                io.Boolean.Input(
                    id="remember_stack",
                    default=False,
                    display_name="Remember stack across batch",
                    tooltip=(
                        "If enabled, stack is copied at output leading to changes being remembered during batch operations (node runs multiple times in sucession). If disabled each batch gets it's own copy of the stack."
                    ),
                ),
                MrmthStack.Input(
                    id="stack", tooltip="Access stack between nodes", optional=True
                ),
            ],
            outputs=[
                io.Int.Output(),
                MrmthStack.Output(),
            ],
        )

    tooltip = cleandoc(__doc__)

    @classmethod
    def check_lazy_status(cls, FloatFunc, V, F, remember_stack=False, stack=None):
        # remember_stack ani stack nemění lazy logiku
        return list(checkLazyNew(FloatFunc, V, F, original_input_keys=True))

    @classmethod
    def execute(cls, FloatFunc, V, F, remember_stack=False, stack=None):
        work_stack = {} if stack is None else (stack if remember_stack else copy.deepcopy(stack))

        variables = {}
        # Populate aliases
        variables["a"] = V.get("V0", 0)
        variables["b"] = V.get("V1", 0)
        variables["c"] = V.get("V2", 0)
        variables["d"] = V.get("V3", 0)
        variables["w"] = F.get("F0", 0.0)
        variables["x"] = F.get("F1", 0.0)
        variables["y"] = F.get("F2", 0.0)
        variables["z"] = F.get("F3", 0.0)

        # Populate all V inputs
        for k, val in V.items():
            variables[k] = val if val is not None else 0

        # Populate all F inputs
        for k, val in F.items():
            variables[k] = val if val is not None else 0.0


        v_stacked, v_cnt = get_v_variable(variables)
        if v_stacked is not None:
            variables["V"] = v_stacked
            variables["Vcnt"] = float(v_cnt)
            variables["V_count"] = float(v_cnt)

        f_stacked, f_cnt = get_f_variable(variables, prefix="F")
        if f_stacked is not None:
            variables["F"] = f_stacked
            variables["Fcnt"] = float(f_cnt)
            variables["F_count"] = float(f_cnt)

        tree = None
        if isinstance(FloatFunc, str):
            tree = parse_expr(FloatFunc)
        else:
            tree = FloatFunc
        # scalar execution
        visitor = UnifiedMathVisitor(variables, [1], state_storage=work_stack)
        result = visitor.visit(tree)

        # Result might be float or tensor(scalar)
        if torch.is_tensor(result):
            result = result.flatten()[0].item()
        returned_stack = work_stack if remember_stack else copy.deepcopy(work_stack)
        return (int(result), returned_stack)