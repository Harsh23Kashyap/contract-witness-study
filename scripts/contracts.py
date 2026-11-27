"""Authored integer contracts and structural mutation operators."""

import ast
import copy
from dataclasses import dataclass

import z3


@dataclass(frozen=True)
class Contract:
    id: str
    title: str
    requirement: str
    inputs: tuple[str, ...]
    outputs: tuple[str, ...]
    pre: str
    post: str


TASKS = [
    Contract(
        "absolute",
        "Absolute value",
        "Return the absolute value of x.",
        ("x",),
        ("r",),
        "True",
        "r >= 0 and (r == x or r == -x)",
    ),
    Contract(
        "maximum",
        "Maximum",
        "Return the larger of x and y.",
        ("x", "y"),
        ("r",),
        "True",
        "r >= x and r >= y and (r == x or r == y)",
    ),
    Contract(
        "minimum",
        "Minimum",
        "Return the smaller of x and y.",
        ("x", "y"),
        ("r",),
        "True",
        "r <= x and r <= y and (r == x or r == y)",
    ),
    Contract(
        "clamp",
        "Clamp",
        "Clamp x to the inclusive interval [lo, hi], where lo <= hi.",
        ("x", "lo", "hi"),
        ("r",),
        "lo <= hi",
        "r >= lo and r <= hi and r == (lo if x < lo else (hi if x > hi else x))",
    ),
    Contract(
        "swap",
        "Swap",
        "Return the two integers in the opposite order.",
        ("x", "y"),
        ("a", "b"),
        "True",
        "a == y and b == x",
    ),
    Contract(
        "square-root",
        "Integer square root",
        "For n >= 0, return floor(sqrt(n)).",
        ("n",),
        ("r",),
        "n >= 0",
        "r >= 0 and r*r <= n and (r+1)*(r+1) > n",
    ),
    Contract(
        "division",
        "Division by three",
        "Return the Euclidean quotient and remainder of x divided by three.",
        ("x",),
        ("q", "r"),
        "True",
        "x == 3*q+r and r >= 0 and r < 3",
    ),
    Contract(
        "distance",
        "Integer distance",
        "Return the absolute distance between x and y.",
        ("x", "y"),
        ("r",),
        "True",
        "r >= 0 and (r == x-y or r == y-x)",
    ),
    Contract(
        "sign",
        "Sign",
        "Return -1 for negative x, 0 for zero, and 1 for positive x.",
        ("x",),
        ("r",),
        "True",
        "r >= -1 and r <= 1 and r == (-1 if x < 0 else (0 if x == 0 else 1))",
    ),
    Contract(
        "next-even",
        "Next even integer",
        "Return the smallest even integer greater than or equal to x.",
        ("x",),
        ("r",),
        "True",
        "r >= x and r < x+2 and r % 2 == 0",
    ),
    Contract(
        "sum-difference",
        "Sum and difference",
        "Return s = x+y and d = x-y.",
        ("x", "y"),
        ("s", "d"),
        "True",
        "s == x+y and d == x-y",
    ),
    Contract(
        "saturating-increment",
        "Saturating increment",
        "For 0 <= x <= 9, increment x, saturating at 9.",
        ("x",),
        ("r",),
        "x >= 0 and x <= 9",
        "r >= 0 and r <= 9 and r == (x+1 if x < 9 else 9)",
    ),
]

OPERATORS = {
    "original": "Original",
    "true-and": "Conjoin True",
    "double-negation": "Double negation",
    "drop-conjunct": "Drop a conjunct",
    "bump-constant": "Bump a numeral",
    "tighten-boundary": "Tighten a boundary",
    "negate": "Negate the guarantee",
    "restrict-input": "Restrict an input",
    "tautology": "Replace with True",
}


def expression(source, values):
    """Interpret a small expression language, without eval or executable input."""

    def walk(node):
        match node:
            case ast.Constant(value=v) if isinstance(v, (int, bool)):
                return v
            case ast.Name(id=name):
                return values[name]
            case ast.BoolOp(op=ast.And(), values=items):
                return z3.And(*[walk(x) for x in items])
            case ast.BoolOp(op=ast.Or(), values=items):
                return z3.Or(*[walk(x) for x in items])
            case ast.UnaryOp(op=ast.Not(), operand=x):
                return z3.Not(walk(x))
            case ast.UnaryOp(op=ast.USub(), operand=x):
                return -walk(x)
            case ast.IfExp(test=t, body=a, orelse=b):
                return z3.If(walk(t), walk(a), walk(b))
            case ast.BinOp(left=a, op=op, right=b):
                a, b = walk(a), walk(b)
                if isinstance(op, ast.Add):
                    return a + b
                if isinstance(op, ast.Sub):
                    return a - b
                if isinstance(op, ast.Mult):
                    return a * b
                if isinstance(op, ast.Mod):
                    return a % b
            case ast.Compare(left=a, ops=[op], comparators=[b]):
                a, b = walk(a), walk(b)
                if isinstance(op, ast.Eq):
                    return a == b
                if isinstance(op, ast.NotEq):
                    return a != b
                if isinstance(op, ast.Lt):
                    return a < b
                if isinstance(op, ast.LtE):
                    return a <= b
                if isinstance(op, ast.Gt):
                    return a > b
                if isinstance(op, ast.GtE):
                    return a >= b
        raise ValueError(f"Unsupported expression: {ast.dump(node)}")

    return walk(ast.parse(source, mode="eval").body)


def mutate(task, operator):
    pre, post = task.pre, task.post
    tree = ast.parse(post, mode="eval")
    if operator == "original":
        return pre, post, None
    if operator == "true-and":
        return pre, f"({post}) and True", None
    if operator == "double-negation":
        return pre, f"not (not ({post}))", None
    if operator == "negate":
        return pre, f"not ({post})", None
    if operator == "restrict-input":
        return f"({pre}) and {task.inputs[0]} == 0", post, None
    if operator == "tautology":
        return pre, "True", None
    if operator == "drop-conjunct":
        assert isinstance(tree.body, ast.BoolOp) and isinstance(tree.body.op, ast.And)
        tree.body.values = tree.body.values[1:]
        if len(tree.body.values) == 1:
            tree.body = tree.body.values[0]
    elif operator == "bump-constant":
        target = next(
            (n for n in ast.walk(tree) if isinstance(n, ast.Constant) and type(n.value) is int),
            None,
        )
        if target is None:
            return pre, post, "No integer numeral in the postcondition"
        target.value += 1
    elif operator == "tighten-boundary":
        replacements = {ast.LtE: ast.Lt, ast.GtE: ast.Gt}
        target = next(
            (
                n
                for n in ast.walk(tree)
                if isinstance(n, ast.Compare) and type(n.ops[0]) in replacements
            ),
            None,
        )
        if target is None:
            return pre, post, "No inclusive inequality in the postcondition"
        target.ops[0] = replacements[type(target.ops[0])]()
    else:
        raise ValueError(operator)
    return pre, ast.unparse(ast.fix_missing_locations(copy.deepcopy(tree))).strip(), None
