def my_and(a, b):
    if a == True:
        return b == True
    return False


def my_or(a, b):
    if a == True:
        return True
    return b == True


def my_not(a):
    return a == False


def my_implies(a, b):
    if a == True:
        return b == True
    return True


def evaluate(expr):
    """Recursively evaluate a boolean leaf or operator tuple tree."""
    if isinstance(expr, bool):
        return expr

    if not isinstance(expr, tuple) or len(expr) == 0:
        raise ValueError(f"Invalid expression: {expr!r}")

    op = expr[0]

    if op == "not":
        if len(expr) != 2:
            raise ValueError(f"'not' expects 1 operand, got: {expr!r}")
        return my_not(evaluate(expr[1]))

    if op == "and":
        if len(expr) != 3:
            raise ValueError(f"'and' expects 2 operands, got: {expr!r}")
        left = evaluate(expr[1])
        right = evaluate(expr[2])
        return my_and(left, right)

    if op == "or":
        if len(expr) != 3:
            raise ValueError(f"'or' expects 2 operands, got: {expr!r}")
        left = evaluate(expr[1])
        right = evaluate(expr[2])
        return my_or(left, right)

    if op == "implies":
        if len(expr) != 3:
            raise ValueError(f"'implies' expects 2 operands, got: {expr!r}")
        left = evaluate(expr[1])
        right = evaluate(expr[2])
        return my_implies(left, right)

    raise ValueError(f"Unknown operator: {op!r}")
