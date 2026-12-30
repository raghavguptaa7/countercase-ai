"""Translate selected Java and C++ syntax into the bounded runner's node types."""

import ast
import re
import tree_sitter_cpp
import tree_sitter_java
from tree_sitter import Language, Parser

GRAMMARS = {
    "java": Language(tree_sitter_java.language()),
    "cpp": Language(tree_sitter_cpp.language()),
}
BINARY = dict(
    zip(
        "+ - * / % < > <= >= == != && ||".split(),
        (
            ast.Add,
            ast.Sub,
            ast.Mult,
            ast.Div,
            ast.Mod,
            ast.Lt,
            ast.Gt,
            ast.LtE,
            ast.GtE,
            ast.Eq,
            ast.NotEq,
            ast.And,
            ast.Or,
        ),
    )
)


def text(n):
    return n.text.decode()


def children(n):
    return [c for c in n.named_children if not c.type.endswith("comment")]


def reject(n):
    raise ValueError(f"Line {n.start_point.row}: unsupported {n.type}")


def expression(n):
    t = n.type
    parts = children(n)
    if t == "identifier":
        return ast.Name(id=text(n), ctx=ast.Load())
    if t in ("decimal_integer_literal", "number_literal") and re.fullmatch(
        "-?(0|[1-9][0-9]*)", text(n)
    ):
        return ast.Constant(value=int(text(n)))
    if (
        t in ("condition_clause", "parenthesized_expression", "subscript_argument_list")
        and len(parts) == 1
    ):
        return expression(parts[0])
    if (
        t in ("array_access", "subscript_expression")
        and len(parts) == 2
        and text(parts[0]) == "a"
    ):
        return ast.Subscript(
            value=expression(parts[0]), slice=expression(parts[1]), ctx=ast.Load()
        )
    if text(n) in ("a.length", "a.size()"):
        return ast.Call(
            func=ast.Name(id="len", ctx=ast.Load()),
            args=[ast.Name(id="a", ctx=ast.Load())],
            keywords=[],
        )
    if t in ("method_invocation", "call_expression"):
        args = n.child_by_field_name("arguments")
        name = n.text[: args.start_byte - n.start_byte].decode().strip()
        if (
            name in ("Math.min", "Math.max", "min", "max", "std::min", "std::max")
            and len(children(args)) == 2
        ):
            return ast.Call(
                func=ast.Name(id=name[-3:], ctx=ast.Load()),
                args=list(map(expression, children(args))),
                keywords=[],
            )
    if t == "unary_expression" and text(n)[0] in "+-!":
        op = {"+": ast.UAdd, "-": ast.USub, "!": ast.Not}[text(n)[0]]
        return ast.UnaryOp(op=op(), operand=expression(parts[0]))
    if t == "binary_expression":
        operator = BINARY.get(text(n.child_by_field_name("operator")))
        if not operator:
            reject(n)
        left, right = map(expression, parts)
        if issubclass(operator, ast.cmpop):
            return ast.Compare(left=left, ops=[operator()], comparators=[right])
        if issubclass(operator, ast.boolop):
            return ast.BoolOp(op=operator(), values=[left, right])
        return ast.BinOp(left=left, op=operator(), right=right)
    reject(n)


def statements(n):
    t = n.type
    parts = children(n)
    field = n.child_by_field_name
    if t in ("block", "compound_statement"):
        return [stmt for child in parts for stmt in statements(child)]
    if t in ("else_clause", "expression_statement") and len(parts) == 1:
        return statements(parts[0])
    if t in ("local_variable_declaration", "declaration"):
        if (
            len(parts) != 2
            or text(parts[0]) not in ("int", "long")
            or parts[1].type not in ("init_declarator", "variable_declarator")
        ):
            reject(n)
        pair = children(parts[1])
        if len(pair) != 2 or pair[0].type != "identifier":
            reject(n)
        stmt = ast.Assign(targets=[expression(pair[0])], value=expression(pair[1]))
    elif t == "update_expression" and parts[0].type == "identifier":
        op = ast.Add() if any(c.type == "++" for c in n.children) else ast.Sub()
        stmt = ast.AugAssign(
            target=expression(parts[0]), op=op, value=ast.Constant(value=1)
        )
    elif t == "assignment_expression" and parts[0].type == "identifier":
        op = text(field("operator"))
        target, value = map(expression, parts)
        if op == "=":
            stmt = ast.Assign(targets=[target], value=value)
        elif op in ("+=", "-=", "*=", "/=", "%="):
            stmt = ast.AugAssign(target=target, op=BINARY[op[0]](), value=value)
        else:
            reject(n)
    elif t == "return_statement" and len(parts) == 1:
        stmt = ast.Return(value=expression(parts[0]))
    elif t == "if_statement":
        alt = field("alternative")
        stmt = ast.If(
            test=expression(field("condition")),
            body=statements(field("consequence")),
            orelse=statements(alt) if alt else [],
        )
    elif t in ("while_statement", "for_statement"):
        body = statements(field("body"))
        if t == "for_statement":
            if len(parts) != 4 or not field("condition") or not field("update"):
                reject(n)
            body += statements(field("update"))
        stmt = ast.While(test=expression(field("condition")), body=body, orelse=[])
    else:
        reject(n)
    # One wrapper line makes the zero-based parser row match the editor.
    stmt.lineno = n.start_point.row
    return statements(parts[0]) + [stmt] if t == "for_statement" else [stmt]


def translate(code, language):
    start = "class S { int solve(){" if language == "java" else "int solve(){"
    source = start + "\n" + code + "\n" + "}" * start.count("{")
    root = Parser(GRAMMARS[language]).parse(source.encode()).root_node
    if root.has_error or len(children(root)) != 1 or root.descendant_count > 1500:
        raise ValueError("Check syntax and enter only a short function body.")
    function = children(root)[0]
    if language == "java":
        members = children(function.child_by_field_name("body"))
        if len(members) != 1:
            reject(function)
        function = members[0]
    return statements(function.child_by_field_name("body"))
