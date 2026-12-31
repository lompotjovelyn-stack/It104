# -*- coding: utf-8 -*-
"""Simple fact and rule engine using unification and backward chaining."""


def is_variable(term):
    return isinstance(term, str) and bool(term) and term[0].isupper()


def matches(pattern, fact, bindings=None):
    """Match a pattern against a fact and return bindings, or None."""
    if bindings is None:
        bindings = {}
    bindings = bindings.copy()

    if not isinstance(pattern, tuple) or not isinstance(fact, tuple):
        if is_variable(pattern):
            if is_variable(fact) and pattern == fact:
                return bindings
            if pattern in bindings:
                bound = bindings[pattern]
                if bound == pattern:
                    bindings[pattern] = fact
                    return bindings
                return bindings if bound == fact else None
            bindings[pattern] = fact
            return bindings
        return bindings if pattern == fact else None

    if len(pattern) != len(fact):
        return None

    for pattern_term, fact_term in zip(pattern, fact):
        result = matches(pattern_term, fact_term, bindings)
        if result is None:
            return None
        bindings = result
    return bindings


def substitute(term, bindings):
    if is_variable(term):
        seen = set()
        while term in bindings and term not in seen:
            seen.add(term)
            value = bindings[term]
            if not is_variable(value):
                return value
            term = value
        return term
    if isinstance(term, tuple):
        return tuple(substitute(item, bindings) for item in term)
    return term


def solve_goals(goals, facts, rules, bindings=None, depth=0, active=None):
    if bindings is None:
        bindings = {}
    if active is None:
        active = set()
    if depth > 60:
        return []
    if not goals:
        return [bindings]

    goal = substitute(goals[0], bindings)
    remaining = goals[1:]
    signature = (goal, tuple(sorted(bindings.items())))
    if signature in active:
        return []

    next_active = active | {signature}
    answers = []

    for fact in facts:
        result = matches(goal, fact, bindings)
        if result is not None:
            answers.extend(
                solve_goals(remaining, facts, rules, result, depth + 1, next_active)
            )

    for head, conditions in rules:
        head_result = matches(head, goal, bindings)
        if head_result is not None:
            answers.extend(
                solve_goals(
                    [substitute(condition, head_result) for condition in conditions]
                    + remaining,
                    facts,
                    rules,
                    head_result,
                    depth + 1,
                    next_active,
                )
            )

    unique = []
    seen = set()
    for answer in answers:
        key = tuple(sorted(answer.items()))
        if key not in seen:
            seen.add(key)
            unique.append(answer)
    return unique


def query(goal, facts, rules):
    """Return every binding satisfying a goal using facts first, then rules."""
    return solve_goals([goal], facts, rules)
