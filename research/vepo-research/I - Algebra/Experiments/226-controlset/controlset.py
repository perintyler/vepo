"""Minimum number of jobs whose relative order forces a desired schedule language."""
from typing import NamedTuple

from checkplan import linearize
from consider import generators
from flexible import extend
from progress import _bits
from residuals import upsets


class Control(NamedTuple):
    word: tuple
    direct: int
    calls: int
    exact: bool


def minimum(base, targets, limit=100000):
    """targets are the complete maximal cones within base. Return a safe subsequence."""
    up = upsets(base)
    calls = 0

    def endpoint_order(order, selected):
        seq = linearize(order, (1 << len(order))-1, ())
        return tuple(v for v in seq if selected >> v & 1)

    def problem(q):
        rows = []
        direct = 0
        for x, y in generators(tuple(q)):
            if not base[y] >> x & 1:
                direct |= (1 << x) | (1 << y)
                rows.append(tuple((i, j) for i in _bits(up[x]) for j in _bits(base[y] & ~q[i])))
        return endpoint_order(q, direct), q, rows

    problems = sorted((problem(q) for q in targets), key=lambda z: len(z[0]))
    if not problems:
        raise ValueError("no accepted order")
    answer = problems[0][0]
    direct = len(answer)

    def search(order, selected, rows):
        nonlocal answer, calls
        if calls >= limit:
            raise OverflowError("controller budget")
        calls += 1
        if selected.bit_count() >= len(answer):
            return
        active = []
        domains = []
        for row in rows:
            left = right = 0
            pairs = []
            for i, j in row:
                if order[i] >> j & 1:
                    continue
                if selected >> i & selected >> j & order[j] >> i & 1:
                    break
                left |= 1 << i
                right |= 1 << j
                pairs.append((i, j))
            else:
                if not pairs:
                    return
                active.append(pairs)
                domains.extend(m for m in (left, right) if not m & selected)
        if not active:
            answer = endpoint_order(order, selected)
            return
        packed = bound = 0
        for mask in sorted(domains, key=int.bit_count):
            if not mask & packed:
                packed |= mask
                bound += 1
        if selected.bit_count()+bound >= len(answer):
            return
        def key(edge):
            bits = ((1 << edge[0]) | (1 << edge[1])) & ~selected
            return bits.bit_count(), -sum(bool(bits & m) for m in domains), edge
        options = min(active, key=len)
        rest = [row for row in active if row is not options]
        for i, j in sorted(options, key=key):
            extra = selected | (1 << i) | (1 << j)
            if extra.bit_count() < len(answer):
                search(extend(order, i, j), extra, rest)
            if selected.bit_count()+bound >= len(answer):
                return

    try:
        for word, q, rows in problems:
            search(q, 0, rows)
    except OverflowError:
        return Control(answer, direct, calls, False)
    return Control(answer, direct, calls, True)


def impose(base, word):
    """Scheduling closure. Other job dependencies remain unchanged."""
    if len(set(word)) < len(word):
        raise ValueError("duplicate")
    q = tuple(base)
    for i, j in zip(word, word[1:]):
        q = extend(q, i, j)
    return q
