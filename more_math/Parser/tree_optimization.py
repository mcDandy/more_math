import functools
import math

from antlr4 import TerminalNode

from .antlr_router import get_antlr_modules

_, MathExprParser, _ = get_antlr_modules()


_CONSTANT_CONTEXTS = {
    "ExprContext",
    "EqExpContext", "NeExpContext", "ToRelationalContext",
    "GtExpContext", "GeExpContext", "LtExpContext", "LeExpContext", "ToShiftContext",
    "ToAddContext",
    "AddExpContext", "SubExpContext", "ToMulContext",
    "MulExpContext", "DivExpContext", "FloorDivExpContext", "ModExpContext", "ToPowContext",
    "PowExpContext", "ToUnaryContext", "UnaryPlusContext", "UnaryMinusContext", "ToIndexContext",
    "ToAtomContext", "NumberExpContext", "ConstantExpContext", "BooleanExpContext",
    "NanExpContext", "InfExpContext", "ParenExpContext", "TernaryExpContext",
}
_CONSTANT_TOKENS = {
    getattr(MathExprParser, name)
    for name in (
        "NUMBER", "CONSTANT", "TRUE", "FALSE", "NAN", "INF",
        "PLUS", "MINUS", "MULT", "DIV", "FLOOR_DIV", "MOD", "POW",
        "GT", "GE", "LT", "LE", "EQ", "NE",
        "LPAREN", "RPAREN", "QUESTION", "COLON",
    )
}


@functools.lru_cache(maxsize=None)
def _folded_context_type(context_type):
    return type(
        f"Folded{context_type.__name__}",
        (context_type,),
        {
            "accept": lambda self, visitor: visitor.visitFoldedConstant(self),
            "getText": lambda self: self._folded_text,
        },
    )


def _literal_number(text):
    text = text.replace("_", "")
    if text.lower().startswith(("0x", "0b")):
        return float(int(text, 0))
    return float(text)


def _constant_value(node, known_values):
    if node in known_values:
        return known_values[node]

    kind = type(node).__name__
    if kind == "NumberExpContext":
        return _literal_number(node.NUMBER().getText())
    if kind == "ConstantExpContext":
        return math.pi if node.CONSTANT().getText().lower() == "pi" else math.e
    if kind == "BooleanExpContext":
        return 1.0 if node.TRUE() else 0.0
    if kind == "NanExpContext":
        return float("nan")
    if kind == "InfExpContext":
        return float("inf")

    children = [
        child for child in node.children or ()
        if not isinstance(child, TerminalNode)
    ]
    if kind == "ParenExpContext":
        return _constant_value(node.expr(), known_values)
    if kind in {
        "ExprContext", "ToRelationalContext", "ToShiftContext", "ToAddContext",
        "ToMulContext", "ToPowContext", "ToUnaryContext", "ToIndexContext", "ToAtomContext",
    } and len(children) == 1:
        return _constant_value(children[0], known_values)
    if kind == "UnaryPlusContext":
        return +_constant_value(node.unaryExpr(), known_values)
    if kind == "UnaryMinusContext":
        return -_constant_value(node.unaryExpr(), known_values)
    if kind == "TernaryExpContext":
        condition = _constant_value(node.compExpr(), known_values)
        return _constant_value(node.expr(0) if bool(condition) else node.expr(1), known_values)

    binary_nodes = {
        "AddExpContext": ("addExpr", "mulExpr", lambda a, b: a + b),
        "SubExpContext": ("addExpr", "mulExpr", lambda a, b: a - b),
        "MulExpContext": ("mulExpr", "unaryExpr", lambda a, b: a * b),
        "DivExpContext": ("mulExpr", "unaryExpr", lambda a, b: a / b),
        "FloorDivExpContext": ("mulExpr", "unaryExpr", lambda a, b: math.floor(a / b)),
        "ModExpContext": ("mulExpr", "unaryExpr", lambda a, b: a % b),
        "PowExpContext": ("indexExpr", "unaryExpr", lambda a, b: a ** b),
        "EqExpContext": ("compExpr", "relationalExpr", lambda a, b: a == b),
        "NeExpContext": ("compExpr", "relationalExpr", lambda a, b: a != b),
        "GtExpContext": ("relationalExpr", "shiftExpr", lambda a, b: a > b),
        "GeExpContext": ("relationalExpr", "shiftExpr", lambda a, b: a >= b),
        "LtExpContext": ("relationalExpr", "shiftExpr", lambda a, b: a < b),
        "LeExpContext": ("relationalExpr", "shiftExpr", lambda a, b: a <= b),
    }
    binary = binary_nodes.get(kind)
    if binary is not None:
        left, right, operation = binary
        return operation(
            _constant_value(getattr(node, left)(), known_values),
            _constant_value(getattr(node, right)(), known_values),
        )

    raise ValueError("Not a foldable constant expression")


def optimize_tree(tree):
    """Fold safe literal expressions and select constant branches in an ANTLR tree."""
    nodes = []
    pending = [tree]
    while pending:
        node = pending.pop()
        if isinstance(node, TerminalNode):
            continue
        nodes.append(node)
        pending.extend(node.children or ())

    folded_values = {}
    for node in reversed(nodes):
        if type(node).__name__ not in _CONSTANT_CONTEXTS or not node.children:
            continue
        if type(node).__name__ == "TernaryExpContext":
            condition = node.compExpr()
            branches = node.expr()
            if condition in folded_values:
                selected = branches[0] if bool(folded_values[condition]) else branches[1]
                if selected in folded_values:
                    folded_values[node] = folded_values[selected]
            continue
        if not all(
            child.getSymbol().type in _CONSTANT_TOKENS
            if isinstance(child, TerminalNode)
            else child in folded_values
            for child in node.children
        ):
            continue
        try:
            folded_values[node] = _constant_value(node, folded_values)
        except (ArithmeticError, TypeError, ValueError, OverflowError):
            pass

    branch_replacements = []
    for node in nodes:
        kind = type(node).__name__
        if kind == "TernaryExpContext":
            condition = node.compExpr()
            if condition in folded_values and node not in folded_values:
                selected = node.expr(0) if bool(folded_values[condition]) else node.expr(1)
                branch_replacements.append((node.parentCtx, node, selected))
        elif kind == "IfStmtContext":
            conditions = node.expr()
            bodies = node.stmt()
            for index, condition in enumerate(conditions):
                if condition not in folded_values:
                    break
                if bool(folded_values[condition]):
                    wrapper = node.parentCtx
                    branch_replacements.append((wrapper.parentCtx, wrapper, bodies[index]))
                    break
            else:
                wrapper = node.parentCtx
                if len(bodies) > len(conditions):
                    branch_replacements.append((wrapper.parentCtx, wrapper, bodies[-1]))
                else:
                    branch_replacements.append((wrapper.parentCtx, wrapper, None))

    for parent, old_node, selected in branch_replacements:
        if parent is None or old_node not in parent.children:
            continue
        index = parent.children.index(old_node)
        if selected is None:
            parent.children.pop(index)
        else:
            parent.children[index] = selected
            selected.parentCtx = parent

    for node, value in folded_values.items():
        if not node.children or type(node).__name__ in {
            "NumberExpContext", "ConstantExpContext", "BooleanExpContext", "NanExpContext", "InfExpContext"
        }:
            continue
        parent = node.parentCtx
        while parent is not None and parent not in folded_values:
            parent = parent.parentCtx
        if parent is not None:
            continue
        for child in node.children:
            if child is not None:
                child.parentCtx = None
        folded_text = node.getText()
        node.__class__ = _folded_context_type(type(node))
        node._folded_value = value
        node._folded_text = folded_text
        node.children = []

    return tree
