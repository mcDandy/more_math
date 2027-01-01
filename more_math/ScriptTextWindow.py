from comfy_api.latest import io
from .helper_functions import parse_expr
from .ParseTree import MrmthParseTree
from .Parser.dead_code import remove_dead_code
from .Parser.tree_optimization import optimize_tree

class ScriptTextInput(io.ComfyNode):
    """
    Outputs a parsed math expression as a tree so other math nodes can share one script.
    """

    @classmethod
    def define_schema(cls) -> io.Schema:
        return io.Schema(
            node_id="mrmth_ScriptInput",
            description="Edits a multi-line math expression in a script window and outputs the parsed tree.",
            category="More math",
            display_name="Script input",
            inputs=[
                io.String.Input(id="script", multiline=True),
            ],
            outputs=[
                MrmthParseTree.Output()
            ],
        )

    @classmethod
    def validate_inputs(cls, script, **kwargs):
        try:
            parse_expr(script)
        except ValueError as error:
            return str(error)
        return True

    @classmethod
    def execute(cls, script):
        tree = parse_expr.__wrapped__(script)
        return (optimize_tree(remove_dead_code(tree)),)
