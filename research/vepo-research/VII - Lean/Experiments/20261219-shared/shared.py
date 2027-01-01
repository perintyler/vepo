"""Finite oracles for Shared, Tags and Cache. Bits denote passing coordinates."""
from collections import Counter
from itertools import product, combinations
from functools import reduce
from operator import and_, or_


def subsets(items):
    seq = tuple(items)
    for n in range(len(seq)+1):
        yield from map(frozenset, combinations(seq, n))


def sub(s, g):
    return (s & g) == s


def key(f, g):
    return reduce(or_, (t for t in f if sub(t, g)), 0)


def hull(r, s):
    return reduce(and_, (g for g in r if sub(s, g)), 3)


def check_hulls():
    stats = Counter()
    for r, f, s in product(subsets(range(4)), subsets(range(4)), range(4)):
        rows = {g: tuple(sub(t, g) for t in f) for g in r}
        safe = all(rows[g] != rows[k] or sub(s, g) == sub(s, k)
                   for g, k in product(r, repeat=2))
        m = hull(r, s)
        n = hull(r, key(f, m))
        test = sub(s, n)
        assert safe or not test
        if (m in r and n in r) or (any(sub(s, g) for g in r) and
                                    all((g & k) in r for g, k in product(r, repeat=2))):
            assert safe == test
            stats["equivalence cases"] += 1
        if safe and not test:
            stats["necessity fails"] += 1
        if test and not sub(s, key(f, s)):
            stats["beyond literal union"] += 1
        stats["cases"] += 1
    assert hull({0, 3}, key({1}, hull({0, 3}, 2))) == 3
    print("hulls", dict(stats))


def check_tags():
    count = 0
    for req in product(range(4), repeat=2):
        def answers(row, schedule):
            return tuple(("failure", d) if d else ("value", sub(t, row))
                         for t, d in zip(req, schedule))

        def code(row, schedule):
            return schedule, key([t for t, d in zip(req, schedule) if d == 0], row)

        for g, k, u, v in product(range(4), range(4), product(range(3), repeat=2),
                                  product(range(3), repeat=2)):
            assert (answers(g, u) == answers(k, v)) == (code(g, u) == code(k, v))
            count += 1
    print("tagged row pairs", count)


def plans(trace, costs, slots, budget):
    states = {(frozenset(), ())}
    for x in trace:
        states = {(after, pattern+(flag,)) for before, pattern in states
                  for flag in (False, True) if not flag or x in before
                  for after in subsets(before if x is None else before | {x})
                  if len(after) <= slots and sum(costs[y] for y in after) <= budget}
    return {pattern for _, pattern in states}


def check_cache():
    count = improved = 0
    mapping = {0: 0, 1: 0, 2: 1, None: None}
    for trace, slots, budget in product(product([0, 1, 2, None], repeat=4),
                                         range(3), range(4)):
        old = plans(trace, [1, 2, 2], slots, budget)
        new = plans([mapping[x] for x in trace], [1, 2], slots, budget)
        assert old <= new
        count += 1
        improved += old < new
    assert (False, True) in plans([0, 0], [1], 1, 1)
    assert (False, True) not in plans([0, 0], [2], 1, 1)
    assert (False, True) not in plans([0, None], [1], 1, 1)
    print("traces and capacities", count, "strict hit-pattern gains", improved)


if __name__ == "__main__":
    check_hulls()
    check_tags()
    check_cache()
