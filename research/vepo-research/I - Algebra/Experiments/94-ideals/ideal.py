"""Exact comparison suites for Boolean words observed on prerequisite ideals."""

from collections import Counter, defaultdict
from math import gcd

from context import Copy, contextual, ideal_suite
from flat import _inspect, _independent
from support import _alternates, _cyclic_masks, _runs


def _cones(keys, requires):
    # The principal ideal of i is the smallest supplied ideal containing i.
    family = ideal_suite(keys, requires)
    return {i: min((s for s in family if i in s), key=len) for i in keys}


def _basis(settings, columns, max_shift, work):
    g = gcd(*(d for _, terms in columns for _, d in terms)) or 1
    if any(sum(abs(d) for _, d in terms) // g > max_shift for _, terms in columns):
        work['width_fallback'] += 1
        return settings
    kept = []
    pivots = {}
    for s in settings:
        row = [1]
        for i, terms in columns:
            d = sum(abs(v) for j, v in terms if (j in s) == (v > 0))
            row.append(1 << (d // g) if i in s else 0)
        if _independent(row, pivots, None, work):
            kept.append(s)
    return tuple(kept)


def ideal_comparisons(first, second, requires, *, compress=True, transport=True,
                      max_shift=8192,
                      limit=3_000_000, work=None):
    """Complete mask suite for equality of fixed fillings with public lengths.

    Stages are (width,) and (name, width0, width1). Each dependency is
    (event, prerequisite). All returned masks are legal ideals. A candidate
    budget overflow raises. Width overflow only skips optional compression.
    """
    if work is None:
        work = Counter()
    p = tuple(map(tuple, first))
    q = tuple(map(tuple, second))
    names = {}
    columns = {}
    z, a = _inspect(p, names, columns)
    y, b = _inspect(q, names, columns)
    deps = tuple(requires)
    for i, j in deps:
        names.setdefault(i, len(names))
        names.setdefault(j, len(names))
    cones = _cones(names, deps)
    if z != y:
        return (frozenset(),)
    if a != b:
        return (min((cones[i] for i in names if a[i] != b[i]), key=len),)

    if transport:
        settings = (frozenset(), frozenset(names), *cones.values())
        for source, target in ((p, q), (q, p)):
            work['alignment_masks'] += len(set(settings))
            if isinstance(contextual(source, target, settings), Copy):
                work['transport'] += 1
                return tuple(dict.fromkeys(settings[:2]))

    def sequence(plan):
        return [g[0] for g in plan if len(g) == 3 and (g[1] or g[2])]

    left, right = sequence(p), sequence(q)
    r = max(max(Counter(left).values(), default=0),
            max(Counter(right).values(), default=0))
    cap = max(2, 4 * r - 4)
    moving = {g[0] for g in p + q if len(g) == 3 and g[1] != g[2]}
    word = _runs(left + right[::-1])
    pos = defaultdict(list)
    for j, i in enumerate(word):
        pos[i].append(j)

    candidates = [frozenset()]
    seen = 0
    stack = [((), list(pos), frozenset())]
    while stack:
        chosen, possible, base = stack.pop()
        for j, i in enumerate(possible):
            seen += 1
            if seen > limit:
                raise OverflowError('antichain search limit')
            group = chosen + (i,)
            k = len(group)
            if 3 <= k <= 9:
                ix = {x: t for t, x in enumerate(group)}
                sub = _runs(ix[x] for x in word if x in ix)
                if not _cyclic_masks(sub, k)[-1]:
                    work['forbidden'] += 1
                    continue
            mask = base | cones[i]
            candidates.append(mask)
            if k < cap:
                tail = [x for x in possible[j + 1:]
                        if x not in cones[i] and i not in cones[x]
                        and (x in moving or i in moving)
                        and _alternates(pos[x], pos[i])]
                if tail:
                    stack.append((group, tail, mask))
    work['enumerated'] += seen
    work['before'] += len(candidates)
    settings = tuple(candidates)
    return _basis(settings, columns, max_shift, work) if compress else settings
