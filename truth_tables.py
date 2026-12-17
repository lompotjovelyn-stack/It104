# -*- coding: utf-8 -*-
"""Truth-table enumeration and logical equivalence helpers."""

from itertools import product
import re

from logic_ops import evaluate


def assignments(variables):
    """Return every True/False assignment for a list of variable names."""
    return [
        dict(zip(variables, values))
        for values in product((True, False), repeat=len(variables))
    ]


def _parse_expression(expr):
    if isinstance(expr, tuple):
        return expr

    if isinstance(expr, bool):
        return expr

    if not isinstance(expr, str):
        raise ValueError(f"Invalid expression: {expr!r}")

    expr = expr.strip()
    if expr.lower() == "true":
        return True
    if expr.lower() == "false":
        return False

    tokens = re.findall(r"[A-Za-z_][A-Za-z0-9_]*|[()]|->|=>", expr)
    compact = "".join(tokens)
    compact_source = re.sub(r"\s+", "", expr)
    if compact != compact_source:
        raise ValueError(f"Invalid expression syntax: {expr!r}")

    position = 0

    def peek():
        return tokens[position] if position < len(tokens) else None

    def consume():
        nonlocal position
        token = peek()
        position += 1
        return token

    def parse_primary():
        token = peek()
        if token is None:
            raise ValueError(f"Incomplete expression: {expr!r}")
        if token.lower() == "true":
            consume()
            return True
        if token.lower() == "false":
            consume()
            return False
        if token == "(":
            consume()
            result = parse_implies()
            if peek() != ")":
                raise ValueError(f"Missing ')' in expression: {expr!r}")
            consume()
            return result
        if re.match(r"[A-Za-z_][A-Za-z0-9_]*$", token):
            consume()
            return token
        raise ValueError(f"Unexpected token {token!r} in expression: {expr!r}")

    def parse_not():
        if peek() and peek().lower() == "not":
            consume()
            return ("not", parse_not())
        return parse_primary()

    def parse_and():
        result = parse_not()
        while peek() and peek().lower() == "and":
            consume()
            result = ("and", result, parse_not())
        return result

    def parse_or():
        result = parse_and()
        while peek() and peek().lower() == "or":
            consume()
            result = ("or", result, parse_and())
        return result

    def parse_implies():
        result = parse_or()
        if peek() in ("implies", "->", "=>"):
            consume()
            result = ("implies", result, parse_implies())
        return result

    result = parse_implies()
    if position != len(tokens):
        raise ValueError(f"Unexpected token {peek()!r} in expression: {expr!r}")
    return result


def _substitute(expr, assignment):
    if isinstance(expr, str):
        if expr not in assignment:
            raise KeyError(expr)
        return assignment[expr]
    if isinstance(expr, (bool, int)):
        return expr
    if isinstance(expr, tuple):
        return tuple([expr[0]] + [_substitute(item, assignment) for item in expr[1:]])
    raise ValueError(f"Invalid expression node: {expr!r}")


def _evaluate_expression(expr, assignment):
    parsed = _parse_expression(expr)
    filled = _substitute(parsed, assignment)
    return evaluate(filled)


def _variable_names(expr):
    parsed = _parse_expression(expr)
    names = set()

    def collect(node):
        if isinstance(node, str):
            names.add(node)
        elif isinstance(node, tuple):
            for item in node[1:]:
                collect(item)

    collect(parsed)
    return names


def truth_table(expr, variables):
    """Print a truth-table header and one result row per assignment."""
    parsed = _parse_expression(expr)
    print("\t".join(sorted(variables)) + "\tExpr")
    for assignment in assignments(sorted(variables)):
        filled = _substitute(parsed, assignment)
        result = evaluate(filled)
        row = [str(assignment[name]) for name in sorted(variables)]
        print("\t".join(row + [str(result)]))


def equivalent(expr1, expr2, variables):
    """Return True only when both expressions agree for every supplied assignment."""
    parsed1 = _parse_expression(expr1)
    parsed2 = _parse_expression(expr2)
    missing1 = _variable_names(parsed1) - set(variables)
    missing2 = _variable_names(parsed2) - set(variables)
    missing = missing1 | missing2
    if missing:
        raise KeyError(sorted(missing)[0])

    for assignment in assignments(variables):
        value1 = evaluate(_substitute(parsed1, assignment))
        value2 = evaluate(_substitute(parsed2, assignment))
        if value1 != value2:
            return False
    return True


def equivalent_complete(expr1, expr2):
    """Compare expressions over the union of all variables they mention."""
    variables = sorted(_variable_names(expr1) | _variable_names(expr2))
    return equivalent(expr1, expr2, variables)


def is_tautology(expr, variables):
    parsed = _parse_expression(expr)
    return all(evaluate(_substitute(parsed, assignment)) for assignment in assignments(variables))


def is_contradiction(expr, variables):
    parsed = _parse_expression(expr)
    return not any(evaluate(_substitute(parsed, assignment)) for assignment in assignments(variables))
