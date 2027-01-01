"""Capacity-bounded verification of ordered batches of ancestry proofs."""

from typing import NamedTuple

from row_hint import Answer, receive


class Proposal(NamedTuple):
    frame: bytes
    rows: frozenset[int]


class Wave(NamedTuple):
    start: int
    stop: int
    peak: int


class Batch(NamedTuple):
    answers: tuple[Answer, ...]
    waves: tuple[Wave, ...]
    fetches: int


def _layout(sets, capacity):
    if type(capacity) is not int or capacity < 0:
        raise ValueError("expected a nonnegative capacity")
    starts = [0] * len(sets)
    ends = [0] * len(sets)
    last = {}
    for i, rows in enumerate(sets):
        for x in rows:
            if x not in last:
                starts[i] += 1
            last[x] = i
    for i in last.values():
        ends[i] += 1

    waves = []
    begin = resident = carry = 0
    for i, added in enumerate(starts):
        if carry + added > capacity:
            return None, last
        if resident + added > capacity:
            waves.append(Wave(begin, i, resident))
            begin, resident = i, carry
        resident += added
        carry += added - ends[i]
    if sets:
        waves.append(Wave(begin, len(sets), resident))
    return tuple(waves), last


def compile_waves(sets, capacity):
    """Fewest contiguous simultaneous groups with no row reloaded.

    Accept a sequence of row sets. Return None if even some single query
    would overflow once rows needed across that query are counted.
    """
    return _layout(sets, capacity)[0]


class _UnexpectedRow(Exception):
    pass


def verify_batch(queries, proposals, read, *, capacity):
    """Verify one proposed frame per trusted (tips, weights) pair.

    Replay synchronously. Each distinct row is fetched at most once, only
    while following an actual tip or parent edge for its query. A mismatch,
    failed proof or infeasible schedule returns None. Provider errors propagate.
    """
    requests = tuple(queries)
    plans = tuple(proposals)
    if len(requests) != len(plans):
        return None
    if any(type(p) is not Proposal or type(p.rows) is not frozenset
           or any(type(v) is not int for v in p.rows) for p in plans):
        return None
    waves, last = _layout([p.rows for p in plans], capacity)
    if waves is None:
        return None

    cache = {}
    answers = []
    for wave in waves:
        release = []
        for i in range(wave.start, wave.stop):
            tips, weights = requests[i]
            plan = plans[i]
            requested = set()
            unexpected = _UnexpectedRow()

            def fetch(v):
                if v not in plan.rows:
                    raise unexpected
                requested.add(v)
                if v not in cache:
                    cache[v] = tuple(read(v))
                return cache[v]

            try:
                result = receive(plan.frame, tips, weights, fetch, budget=len(plan.rows))
            except _UnexpectedRow as error:
                if error is not unexpected:
                    raise
                return None
            if result is None or requested != plan.rows:
                return None
            answers.append(result)
            release.extend(x for x in requested if last[x] == i)
        for x in release:
            del cache[x]
    return Batch(tuple(answers), waves, len(last))
