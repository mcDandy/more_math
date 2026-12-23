class FunctionValue:
    __slots__ = ("arity",)

    def __init__(self, arity):
        self.arity = arity


class LambdaFunction(FunctionValue):
    __slots__ = ("params", "body", "env")

    def __init__(self, params, body, env):
        super().__init__(len(params))
        self.params = params
        self.body = body
        self.env = env.copy() if env is not None else {}


class NativeFunction(FunctionValue):
    __slots__ = ("function",)

    def __init__(self, arity, function):
        super().__init__(arity)
        self.function = function


class LiftedFunction(FunctionValue):
    __slots__ = ("operands", "torch_op", "scalar_op", "context", "unary")

    def __init__(self, arity, operands, torch_op, scalar_op, context, unary=False):
        super().__init__(arity)
        self.operands = operands
        self.torch_op = torch_op
        self.scalar_op = scalar_op
        self.context = context
        self.unary = unary
