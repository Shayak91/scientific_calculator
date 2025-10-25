"""Safe mathematical expression evaluator for the Scientific Calculator.

Provides safe_eval(expression, degrees=False) which evaluates mathematical
expressions using Python's ast module and a whitelist of allowed operators
and functions from the math module.
"""
from __future__ import annotations

import ast
import math
from typing import Any


class EvalError(Exception):
    pass


class _Config:
    def __init__(self, degrees: bool = False) -> None:
        self.degrees = degrees


def _get_functions(cfg: _Config):
    # Wrap trig functions to respect degrees mode in cfg
    def _wrap_trig(fn):
        return (lambda x: fn(math.radians(x))) if cfg.degrees else (lambda x: fn(x))

    funcs = {
        'sin': _wrap_trig(math.sin),
        'cos': _wrap_trig(math.cos),
        'tan': _wrap_trig(math.tan),
        'asin': (lambda x: math.degrees(math.asin(x))) if cfg.degrees else math.asin,
        'acos': (lambda x: math.degrees(math.acos(x))) if cfg.degrees else math.acos,
        'atan': (lambda x: math.degrees(math.atan(x))) if cfg.degrees else math.atan,
        'sinh': math.sinh,
        'cosh': math.cosh,
        'tanh': math.tanh,
        'exp': math.exp,
        'log': math.log,  # natural log by default; log(x, base) is supported via call
        'log10': math.log10,
        'sqrt': math.sqrt,
        'abs': abs,
        'round': round,
        'floor': math.floor,
        'ceil': math.ceil,
        'pow': math.pow,
        'factorial': math.factorial,
        'degrees': math.degrees,
        'radians': math.radians,
        'hypot': math.hypot,
    }

    return funcs


_ALLOWED_BINOPS = {
    ast.Add: lambda a, b: a + b,
    ast.Sub: lambda a, b: a - b,
    ast.Mult: lambda a, b: a * b,
    ast.Div: lambda a, b: a / b,
    ast.Pow: lambda a, b: a ** b,
    ast.Mod: lambda a, b: a % b,
    ast.FloorDiv: lambda a, b: a // b,
}

_ALLOWED_UNARYOPS = {
    ast.UAdd: lambda a: +a,
    ast.USub: lambda a: -a,
}


def safe_eval(expr: str, degrees: bool = False) -> Any:
    """Evaluate a math expression safely.

    - expr: the expression string. '^' is accepted as power and converted to '**'.
    - degrees: if True, trig functions interpret arguments as degrees.

    Returns a number (int or float).
    Raises EvalError on invalid expressions.
    """
    if not isinstance(expr, str):
        raise EvalError("Expression must be a string")

    # Allow user-friendly caret '^' for power
    expr = expr.replace('^', '**')

    try:
        tree = ast.parse(expr, mode='eval')
    except SyntaxError as e:
        raise EvalError(f"Syntax error: {e}")

    cfg = _Config(degrees=degrees)
    functions = _get_functions(cfg)

    constants = {
        'pi': math.pi,
        'e': math.e,
        'tau': math.tau,
        'inf': math.inf,
        'nan': math.nan,
    }

    def _eval(node: ast.AST):
        if isinstance(node, ast.Expression):
            return _eval(node.body)

        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float, complex)):
                return node.value
            raise EvalError('Only numeric constants are allowed')

        if isinstance(node, ast.Num):  # for older py versions
            return node.n

        if isinstance(node, ast.BinOp):
            op_type = type(node.op)
            if op_type not in _ALLOWED_BINOPS:
                raise EvalError(f'Operator {op_type} not allowed')
            left = _eval(node.left)
            right = _eval(node.right)
            return _ALLOWED_BINOPS[op_type](left, right)

        if isinstance(node, ast.UnaryOp):
            op_type = type(node.op)
            if op_type not in _ALLOWED_UNARYOPS:
                raise EvalError(f'Unary operator {op_type} not allowed')
            operand = _eval(node.operand)
            return _ALLOWED_UNARYOPS[op_type](operand)

        if isinstance(node, ast.Call):
            # only allow simple function names
            if not isinstance(node.func, ast.Name):
                raise EvalError('Only named functions are allowed')
            fname = node.func.id
            if fname not in functions:
                raise EvalError(f'Function {fname} is not allowed')
            args = [_eval(a) for a in node.args]
            # support log(x, base)
            try:
                return functions[fname](*args)
            except TypeError as e:
                raise EvalError(f'Invalid arguments for {fname}: {e}')

        if isinstance(node, ast.Name):
            if node.id in constants:
                return constants[node.id]
            # allow functions used without parentheses? no.
            raise EvalError(f'Name {node.id} is not defined')

        if isinstance(node, ast.Tuple):
            return tuple(_eval(elt) for elt in node.elts)

        raise EvalError(f'Unsupported expression: {ast.dump(node)}')

    return _eval(tree)


if __name__ == '__main__':
    print('Calculator core module. Use safe_eval(expression, degrees=False)')
