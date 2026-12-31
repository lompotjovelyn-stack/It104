# -*- coding: utf-8 -*-
"""IT 405L  --  LABORATORY ACTIVITY 3
A Rule Engine -- Facts, Rules, Queries and Backward Chaining

    Lompot, Jovelyn B.
    2310163-2        slip B04-1        Section B        Group B04

THE VALUES BELOW ARE YOURS ALONE. A classmate may help you understand the work; a classmate
cannot answer it for you, because their answer belongs to their parameters, not to yours.

HOW TO USE THIS FILE
    1. Keep it in the same folder as the code you write. Your activity sheet names that file.
    2. Write your code there, following the steps on your sheet. The markers below are for your
       own notes.
    3. Run THIS file last:   python IT405_A03_2310163-2.py
       It imports your code, computes your stamp and prints one line. Put that line in stamp.txt.

Until you have written the function named at the bottom of this file, running it reports
ModuleNotFoundError or NameError. That is expected -- there is nothing to import yet.

It needs nothing but Python: no internet, no administrator rights and no installation, so it
behaves the same on a laboratory computer, on a borrowed laptop and on your own machine.
"""
import hashlib


# ==================================================================== YOUR PARAMETERS
STUDENT_NO = '2310163-2'

# Your eight family facts.
FACTS = [
    ('ana', 'ben'),
    ('ana', 'kira'),
    ('ben', 'carl'),
    ('kira', 'jom'),
    ('ben', 'nico'),
    ('ben', 'pia'),
    ('pia', 'hugo'),
    ('carl', 'dina'),
]

# The fact step 8 adds.
STEP8 = ('nico', 'nico')


# ==================================================================== YOUR WORK

# ---- Step 1: Represent a fact as a tuple, for example ("parent", "ana", "ben"). Use the eight ... ----



# ---- Step 2: Write matches(pattern, fact) that returns a dictionary of variable bindings, or None. ... ----



# ---- Step 3: Test matches with ("parent", "X", "ben") against your facts. It should bind X to ... ----



# ---- Step 4: Represent a rule as a head and a list of conditions, for example head ("grandparent", ... ----



# ---- Step 5: Write query(goal) that returns every set of bindings satisfying the goal, trying ... ----



# ---- Step 6: Ask for all grandparents. Check the answers by hand against your fact list. ----



# ---- Step 7: Add a rule for ancestor that refers to itself: an ancestor is a parent, or a parent ... ----



# ---- Step 8: Now add STEP8 from your own file and run the ancestor query again. Record exactly ... ----




# ==================================================================== THE STAMP -- DO NOT EDIT
# Computed from YOUR parameters and the answer YOUR OWN code produced. Run this last, and put the
# printed line in stamp.txt.
def stamp(student_no, activity, *values):
    payload = '|'.join([str(student_no).strip(), str(activity)] + [repr(v) for v in values])
    return hashlib.sha256(payload.encode('utf-8')).hexdigest()[:10].upper()


if __name__ == '__main__':
    from rules import matches, query

    # Step 1: put the predicate name and two people into each fact.
    parent_facts = [('parent', a, b) for a, b in FACTS]

    # Step 2/3 demonstration.
    match_rows = []
    for fact in parent_facts:
        bindings = matches(('parent', 'X', 'ben'), fact)
        if bindings is not None:
            match_rows.append(bindings)
    print("STEP 3 - matches(('parent', 'X', 'ben'), facts):")
    print(match_rows)

    grandparent_rule = (
        ('grandparent', 'X', 'Z'),
        [('parent', 'X', 'Y'), ('parent', 'Y', 'Z')],
    )

    ancestor_rules = [
        (('ancestor', 'X', 'Y'), [('parent', 'X', 'Y')]),
        (
            ('ancestor', 'X', 'Z'),
            [('parent', 'X', 'Y'), ('ancestor', 'Y', 'Z')],
        ),
    ]

    # Step 6.
    grandparent_rows = query(
        ('grandparent', 'X', 'Z'),
        parent_facts,
        [grandparent_rule],
    )
    grandparent_pairs = sorted({
        (bindings['X'], bindings['Z'])
        for bindings in grandparent_rows
    })
    print("\nSTEP 6 - grandparents:")
    print(grandparent_pairs)

    # Step 7.
    ancestor_rows = query(
        ('ancestor', 'X', 'Z'),
        parent_facts,
        ancestor_rules,
    )
    ancestor_pairs = sorted({
        (bindings['X'], bindings['Z'])
        for bindings in ancestor_rows
    })
    print("\nSTEP 7 - ancestors:")
    print(ancestor_pairs)

    # Step 8: add the cyclic fact and run the same recursive ancestor query.
    cyclic_facts = parent_facts + [('parent', STEP8[0], STEP8[1])]
    print("\nSTEP 8 - STEP8 cyclic fact:")
    print("Added:", STEP8)
    try:
        cyclic_rows = query(
            ('ancestor', 'X', 'Z'),
            cyclic_facts,
            ancestor_rules,
        )
        cyclic_pairs = sorted({
            (bindings['X'], bindings['Z'])
            for bindings in cyclic_rows
        })
        print("Ancestor query completed safely:")
        print(cyclic_pairs)
        step8_event = "Completed safely with cycle protection"
    except RecursionError as error:
        print("RecursionError:", str(error))
        step8_event = "RecursionError: " + str(error)

    # grandparents -> every grandparent your engine finds, as a tuple of
    #                 (older, younger) tuples, sorted alphabetically.
    grandparents = tuple(grandparent_pairs)
    print(stamp(STUDENT_NO, 3, tuple(tuple(f) for f in FACTS), grandparents))
