"""Bounded batch discovery of alternating checkpoint crossings. See BATCHES.md."""

from dataclasses import dataclass
from functools import cache
from itertools import combinations
from math import comb

from passing import Panel
from reordering import Route, Schedule


@dataclass(frozen=True)
class Batch:
    depth: int
    ranks: tuple[int, ...]
    work: int


@dataclass(frozen=True)
class Discovery:
    word: tuple[str, ...]
    batches: tuple[Batch, ...]
    passed: tuple[tuple[str, ...], ...]
    route: Route
    audited: bool


def _layers(h, depth, audit):
    if audit:
        left = range(1, depth + 1)
    elif depth == h:
        return tuple(range(1, 2 * h, 2))
    else:
        left = range(depth, 0, -2)
    return tuple(sorted(set(left) | {2 * h - i for i in left}))


def plan(n, rounds, *, audit=False, width=15000, budget=15000):
    """Minimize checks in the specified symmetric peeling family within both caps."""
    if (type(n) is not int or not 1 <= n <= 8 or type(audit) is not bool
            or type(rounds) is not int or rounds < 0
            or any(type(v) is not int or not 0 <= v <= 15000 for v in (width, budget))):
        raise ValueError("invalid group size, rounds, audit flag or check limits")

    @cache
    def solve(h, remaining):
        if not h or (h == 1 and not audit):
            return 0, ()
        if not remaining:
            return None
        best = None
        for depth in range(1, h + 1):
            ranks = _layers(h, depth, audit)
            cost = sum(comb(h, (k + 1) // 2) * comb(h, k // 2) for k in ranks)
            if cost > width:
                continue
            tail = solve(h - depth, remaining - 1)
            if tail is None:
                continue
            total = cost + tail[0]
            if best is None or total < best[0]:
                best = total, (Batch(depth, ranks, cost),) + tail[1]
        return best

    result = solve(n, min(rounds, n))
    solve.cache_clear()
    if result is None or result[0] > budget:
        raise ValueError("no peeling plan within the supplied limits")
    return result[1]


def _queries(a, b, gate, known, offset, ranks):
    labels = a + b
    start = frozenset(a)
    left = known[offset]
    remaining = known[len(labels) - offset] - left
    first, second = (b, a) if offset % 2 else (a, b)
    first = tuple(x for x in first if x in remaining)
    second = tuple(x for x in second if x in remaining)
    for k in ranks:
        for u in combinations(first, (k + 1) // 2):
            for v in combinations(second, k // 2):
                flipped = left.union(u, v)
                before = flipped ^ start
                order = (tuple(x for x in labels if x in before) + (gate,)
                         + tuple(x for x in labels if x not in before))
                yield flipped, order


def _decode(known, a, b, offset):
    """Check exposed layers and fill at most one missing rank between hits."""
    word = []
    ranks = sorted(known)
    for i, j in zip(ranks, ranks[1:]):
        if not known[i] < known[j]:
            raise ValueError("passing flip sets are not nested")
        if i == offset and j == len(a + b) - offset and j - i > 2:
            continue
        if j - i > 2:
            raise AssertionError("missing planned layer")
        delta = known[j] - known[i]
        for k in range(i, j):
            choices = delta.intersection(b if k % 2 else a)
            if len(choices) != 1:
                raise ValueError("passing flip sets violate alternation")
            word.append(next(iter(choices)))
    return tuple(word)


def discover(a, b, gate, check, rounds, *, audit=False, width=15000, budget=15000):
    """Call check once per batch. Both endpoint schedules are assumed to pass."""
    if type(a) is not tuple or type(b) is not tuple or len(a) != len(b) or not callable(check):
        raise ValueError("expected equal action groups and a batch checker")
    batches = plan(len(a), rounds, audit=audit, width=width, budget=budget)
    actions = a + b + (gate,)
    Schedule(actions, (gate,))
    start, target = a + (gate,) + b, b + (gate,) + a
    passed = [start, target]
    known = {0: frozenset(), len(a + b): frozenset(a + b)}
    offset = 0
    for batch in batches:
        tests = tuple(_queries(a, b, gate, known, offset, batch.ranks))
        if len(tests) != batch.work:
            raise AssertionError("unexpected batch size")
        replies = check(tuple(w for _, w in tests))
        if (type(replies) is not tuple or len(replies) != len(tests)
                or any(type(y) is not bool for y in replies)):
            raise ValueError("checker must return one Boolean per order in a tuple")
        for (flipped, order), ok in zip(tests, replies):
            if ok:
                if len(flipped) in known:
                    raise ValueError("multiple passing sets at one rank")
                known[len(flipped)] = flipped
                passed.append(order)
        if any(k + offset not in known for k in batch.ranks):
            raise ValueError("no passing set at a queried rank")
        offset += batch.depth
        _decode(known, a, b, offset)
    word = _decode(known, a, b, offset)
    if len(word) != len(a + b):
        raise AssertionError("incomplete crossing word")
    if audit:
        model = Panel(a + b, (gate,), tuple(passed)).strongest()
    else:
        rules = tuple(((x, y), (gate,)) if x in a else ((gate,), (x, y))
                      for x, y in zip(word, word[1:]))
        model = Schedule(actions, (gate,), rules)
    route = model.plan(start, target)
    if not route.connected or not model.verify(start, target, route):
        raise AssertionError("could not verify route")
    return Discovery(word, batches, tuple(passed), route, audit)
