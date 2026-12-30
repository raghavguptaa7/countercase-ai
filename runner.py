"""A bounded interpreter for integer-only Python function bodies."""
import ast
import operator as op

OPS = {ast.Add: op.add, ast.Sub: op.sub, ast.Mult: op.mul,
       ast.FloorDiv: op.floordiv, ast.Mod: op.mod, ast.Eq: op.eq,
       ast.NotEq: op.ne, ast.Lt: op.lt, ast.Gt: op.gt, ast.LtE: op.le,
       ast.GtE: op.ge, ast.USub: op.neg, ast.UAdd: op.pos, ast.Not: op.not_}


def parse(code):
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        raise ValueError(f'Line {e.lineno}: {e.msg}') from e
    nodes = list(ast.walk(tree))
    if len(nodes) > 500:
        raise ValueError('Solution too long')
    allowed = (ast.Module, ast.Assign, ast.AugAssign, ast.Return, ast.For,
               ast.If, ast.While, ast.Name, ast.Constant, ast.BinOp, ast.UnaryOp,
               ast.Load, ast.Store, ast.Call, ast.Subscript, ast.Compare, ast.IfExp,
               ast.BoolOp, ast.And, ast.Or, *OPS)
    for n in nodes:
        if not isinstance(n, allowed):
            raise ValueError(f'Unsupported syntax: {type(n).__name__}')
    return tree.body


class Result(Exception):
    pass


def quotient(x, y):
    """Truncate toward zero without rounding large integers through float."""
    q = abs(x) // abs(y)
    return -q if (x < 0) != (y < 0) else q


def run(body, a, k, record=False, language='python', metrics=None):
    ops = OPS if language == 'python' else {
        **OPS, ast.Div: quotient, ast.Mod: lambda x, y: x - quotient(x, y) * y
    }
    env = {'k': k}
    trace = []
    budget = 12000
    remaining = budget
    line = 0

    def tick():
        nonlocal remaining
        remaining -= 1
        if remaining < 0:
            raise ValueError('Step limit exceeded')

    def integer(x):
        if type(x) not in (int, bool) or x.bit_length() > 64:
            raise ValueError('Expected a bounded integer')
        return int(x)

    def expr(n):
        tick()
        if isinstance(n, ast.Constant):
            return integer(n.value)
        if isinstance(n, ast.Name) and n.id in env:
            return env[n.id]
        if isinstance(n, ast.Subscript) and isinstance(n.value, ast.Name) and n.value.id == 'a':
            index = expr(n.slice)
            if index < 0 and language != 'python':
                raise IndexError('Negative index')
            return a[index]
        if isinstance(n, ast.BinOp):
            return integer(ops[type(n.op)](expr(n.left), expr(n.right)))
        if isinstance(n, ast.UnaryOp):
            return integer(ops[type(n.op)](expr(n.operand)))
        if isinstance(n, ast.Compare):
            v = expr(n.left)
            for cmp, item in zip(n.ops, n.comparators):
                w = expr(item)
                if not ops[type(cmp)](v, w):
                    return 0
                v = w
            return 1
        if isinstance(n, ast.BoolOp):
            for item in n.values:
                v = expr(item)
                if bool(v) == isinstance(n.op, ast.Or):
                    return v if language == "python" else int(bool(v))
            return v if language == "python" else int(bool(v))
        if isinstance(n, ast.IfExp):
            return expr(n.body if expr(n.test) else n.orelse)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name):
            if n.func.id == 'len' and len(n.args) == 1 and isinstance(n.args[0], ast.Name) and n.args[0].id == 'a':
                return len(a)
            if n.func.id in ('min', 'max') and len(n.args) >= 2:
                return (min if n.func.id == 'min' else max)(expr(x) for x in n.args)
        raise ValueError('Unknown variable or unsupported expression')

    def assign(target, v):
        if not isinstance(target, ast.Name) or target.id == 'a':
            raise ValueError('Only scalar variables can be assigned')
        env[target.id] = integer(v)
        if record and len(trace) < 120:
            trace.append([line, target.id, env[target.id]])

    def block(stmts):
        nonlocal line
        for n in stmts:
            tick()
            line = n.lineno
            if isinstance(n, ast.Return):
                raise Result(expr(n.value))
            elif isinstance(n, ast.Assign) and len(n.targets) == 1:
                assign(n.targets[0], expr(n.value))
            elif isinstance(n, ast.AugAssign):
                assign(n.target, ops[type(n.op)](expr(n.target), expr(n.value)))
            elif isinstance(n, ast.If):
                block(n.body if expr(n.test) else n.orelse)
            elif isinstance(n, ast.While) and not n.orelse:
                while expr(n.test):
                    block(n.body)
                    line = n.lineno
            elif isinstance(n, ast.For) and not n.orelse and isinstance(n.iter, ast.Call) and isinstance(n.iter.func, ast.Name) and n.iter.func.id == 'range':
                for i in range(*(expr(arg) for arg in n.iter.args)):
                    tick()
                    line = n.lineno
                    assign(n.target, i)
                    block(n.body)
            else:
                raise ValueError('Unsupported statement')
    try:
        block(body)
        raise ValueError('Missing return')
    except Result as result:
        return result.args[0], trace
    except (ValueError, IndexError, ArithmeticError, TypeError, RecursionError) as e:
        raise ValueError(f'Line {line}: {e}') from e
    finally:
        if metrics is not None:
            metrics["steps"] = min(budget, budget - remaining)
