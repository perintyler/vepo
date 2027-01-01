"""Exact products of independent, finite menus with forbidden rectangles.

A coordinate is a path index. Each domain and each rectangle coordinate is
an integer bit set of available local variant indices. The caller supplies
one additive cost per variant. See CATALOG.md for truncation and limits.
"""

from collections import Counter, defaultdict
from functools import lru_cache


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit
        mask -= bit


def _volume(domains, boxes, costs, work):
    offsets = {}
    pos = 0
    for p, values in enumerate(costs):
        offsets[p] = pos
        pos += len(values)

    def charge(key, n, limit):
        work[key] += n
        if work[key] > limit:
            raise OverflowError(key)

    def trim(items):
        # Keep the full envelope through minimum + 32, and the cheapest
        # witness attaining the unrestricted maximum. A record holds
        # (worst cost, volume, packed choice sets for all processed paths).
        best = {}
        for score, size, mask in items:
            if score not in best or best[score][0] < size:
                best[score] = size, mask
        if not best:
            return ()
        out = []
        for score in sorted(best):
            size, mask = best[score]
            if not out or size > out[-1][1]:
                out.append((score, size, mask))
        kept = tuple(r for r in out if r[0] <= out[0][0] + 32 or r == out[-1])
        charge("retained", len(kept), 300_000)
        return kept

    def join(a, b):
        charge("pairs", len(a) * len(b), 5_000_000)
        return trim((i + j, x * y, u | v) for i, x, u in a for j, y, v in b)

    def profiles(p, domain, predicates):
        # For a fixed set of active exclusions and a cost threshold,
        # union all realizing menus. This maximizes local cardinality.
        active = {0: 0}
        records = defaultdict(list)
        prices = ((costs[p][b.bit_length() - 1], b) for b in bits(domain))
        for price, b in sorted(prices):
            hit = sum(1 << i for i, s in enumerate(predicates) if s & b)
            charge("profiles", len(active), 500_000)
            for old, chosen in tuple(active.items()):
                key = old | hit
                active[key] = active.get(key, 0) | chosen | b
                mask = active[key]
                records[key].append((price, mask.bit_count(), mask << offsets[p]))
        return {key: trim(rows) for key, rows in records.items()}

    def propagate(d, constraints):
        while True:
            remain = set()
            changed = False
            for box in constraints:
                charge("visits", len(box), 4_000_000)
                if any(not d[p] & s for p, s in box):
                    continue
                rest = tuple((p, d[p] & s) for p, s in box if d[p] & ~s)
                if not rest:
                    return None
                if len(rest) == 1:
                    p, s = rest[0]
                    d[p] &= ~s
                    changed = True
                else:
                    remain.add(rest)
            constraints = tuple(sorted(remain))
            if not changed:
                return constraints

    @lru_cache(maxsize=1024)
    def solve(items, constraints):
        charge("states", 1, 50_000)
        d = dict(items)
        constraints = propagate(d, constraints)
        if constraints is None:
            return ()
        graph = defaultdict(set)
        freq = Counter()
        for box in constraints:
            for p, _ in box:
                graph[p].update(q for q, _ in box)
                freq[p] += 1

        out = ((0, 1, 0),)
        for p in list(d):
            if p not in graph:
                out = join(out, profiles(p, d.pop(p), [])[0])
        if not d:
            return out

        remain = set(d)
        parts = []
        while remain:
            todo = [min(remain)]
            part = set()
            while todo:
                p = todo.pop()
                if p in remain:
                    remain.remove(p)
                    part.add(p)
                    todo.extend(graph[p] & remain)
            parts.append(part)
        if len(parts) > 1:
            for part in parts:
                child = tuple((p, d[p]) for p in sorted(part))
                relevant = tuple(b for b in constraints if b[0][0] in part)
                out = join(out, solve(child, relevant))
            return out

        p = min(d, key=lambda v: (-freq[v], d[v].bit_count(), v))
        predicates, others, projections = [], [], []
        for box in constraints:
            pred = dict(box)
            if p in pred:
                predicates.append(pred.pop(p))
                projections.append(tuple(pred.items()))
            else:
                others.append(box)

        if len(predicates) > 4096:
            raise OverflowError("path incidence limit")
        options = profiles(p, d.pop(p), predicates)
        work["branches"] += 1
        child = tuple(sorted(d.items()))
        results = []
        for hit, front in options.items():
            # Once this menu can enter a box, the remaining paths must avoid
            # its projection. Otherwise the entire box becomes irrelevant.
            rest = set(others)
            rest.update(projections[b.bit_length() - 1] for b in bits(hit))
            results.extend(join(front, solve(child, tuple(sorted(rest)))))
        return join(out, trim(results))

    if not all(domains):
        return ()
    try:
        front = solve(tuple(enumerate(domains)), tuple(sorted(boxes)))
        work["cache_hits"] = solve.cache_info().hits
        return tuple((c, v, tuple((m >> offsets[p]) & d for p, d in enumerate(domains)))
                     for c, v, m in front)
    finally:
        solve.cache_clear()
