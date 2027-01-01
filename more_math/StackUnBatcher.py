from comfy_api.latest import io
from .Stack import MrmthStack

class StackUnBatcher(io.ComfyNode):
    """
    Takes a list of stack created during operation running on batched values and outputs the last stack, making it possible to use the stack in non-batched operations after. When used on non-batched stack, it will do nothing.
    """
    @classmethod
    def define_schema(cls) -> io.Schema:
        return io.Schema(
            node_id="mrmth_StackUnBatcher",
            description="Outputs the stack left by a node running on batched values so non-batched nodes can use it.",
            category="More math",
            display_name="Stack UnBatcher",
            is_input_list=True,
            inputs=[
                MrmthStack.Input(id="stack", tooltip="Input stack to unbatch"),
            ],
            outputs=[
                MrmthStack.Output(id="unbatched", tooltip="Unbatched stack output"),
            ])

    @classmethod
    def execute(cls, stack):
        return (stack[-1],)