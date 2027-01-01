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


def _charge(work, key, n, limit):
    work[key] += n
    if work[key] > limit:
        raise OverflowError(key)


def _decompose(domains, boxes, costs, work, empty, unit, leaf, join, alternative):
    """Evaluate a shared decomposition with caller-supplied leaf, AND and OR rules."""
    def profiles(p, domain, predicates):
        # For a fixed set of active exclusions and a cost threshold,
        # union all realizing menus. This maximizes local cardinality.
        active = {0: 0}
        records = defaultdict(list)
        prices = ((costs[p][b.bit_length() - 1], b) for b in bits(domain))
        for price, b in sorted(prices):
            hit = sum(1 << i for i, s in enumerate(predicates) if s & b)
            _charge(work, "profiles", len(active), 500_000)
            for old, chosen in tuple(active.items()):
                key = old | hit
                active[key] = active.get(key, 0) | chosen | b
                mask = active[key]
                records[key].append((price, mask))
        return {key: leaf(p, rows) for key, rows in records.items()}

    def propagate(d, constraints):
        while True:
            remain = set()
            changed = False
            for box in constraints:
                _charge(work, "visits", len(box), 4_000_000)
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
        _charge(work, "states", 1, 50_000)
        d = dict(items)
        constraints = propagate(d, constraints)
        if constraints is None:
            return empty
        graph = defaultdict(set)
        freq = Counter()
        for box in constraints:
            for p, _ in box:
                graph[p].update(q for q, _ in box)
                freq[p] += 1

        out = unit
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
            results.append(join(front, solve(child, tuple(sorted(rest)))))
        return join(out, alternative(results))

    if not all(domains):
        return empty
    try:
        result = solve(tuple(enumerate(domains)), tuple(sorted(boxes)))
        work["cache_hits"] = solve.cache_info().hits
        return result
    finally:
        solve.cache_clear()


def _volume(domains, boxes, costs, work):
    offsets = {}
    pos = 0
    for p, values in enumerate(costs):
        offsets[p] = pos
        pos += len(values)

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
        _charge(work, "retained", len(kept), 300_000)
        return kept

    def join(a, b):
        _charge(work, "pairs", len(a) * len(b), 5_000_000)
        return trim((i + j, x * y, u | v) for i, x, u in a for j, y, v in b)

    def leaf(p, rows):
        return trim((c, m.bit_count(), m << offsets[p]) for c, m in rows)

    def alternative(children):
        return trim(row for child in children for row in child)

    front = _decompose(domains, boxes, costs, work, (), ((0, 1, 0),),
                       leaf, join, alternative)
    return tuple((c, v, tuple((m >> offsets[p]) & d for p, d in enumerate(domains)))
                 for c, v, m in front)


def inclusion(domains, boxes, costs, extra, work):
    """Return minimum cost and per-option volume maxima through minimum + extra.

    An infeasible family has minimum None. A zero maximum excludes the option.
    As for _volume, the caller supplies bounded integer menus. Inside tables
    optimize the subproblem. Outside tables optimize compatible choices on
    all other paths, merging contexts from every use of a shared node.
    """
    if type(extra) is not int or not 0 <= extra <= 32:
        raise ValueError("expected 0..32 extra edits")

    def trim(items):
        best = {}
        for c, v in items:
            best[c] = max(v, best.get(c, 0))
        if not best:
            return ()
        limit = min(best) + extra
        out = []
        for c in sorted(best):
            if c > limit:
                break
            if not out or best[c] > out[-1][1]:
                out.append((c, best[c]))
        _charge(work, "retained", len(out), 300_000)
        return tuple(out)

    def combine(left, right):
        _charge(work, "pairs", len(left) * len(right), 5_000_000)
        return trim((a + b, x * y) for a, x in left for b, y in right)

    inside = [(), ((0, 1),)]
    graph = [(), ()]  # zero and unit
    def node(kind, payload, front):
        if not front:
            return 0
        _charge(work, "nodes", 1, 100_000)
        graph.append((kind, payload))
        inside.append(front)
        return len(graph) - 1

    def leaf(p, rows):
        return node("leaf", (p, rows), trim((c, m.bit_count()) for c, m in rows))

    def join(a, b):
        if not a or not b:
            return 0
        if a == 1 or b == 1:
            return b if a == 1 else a
        return node("and", (a, b), combine(inside[a], inside[b]))

    def alternative(children):
        kids = tuple(k for k in children if k)
        if len(kids) == 1:
            return kids[0]
        return node("or", kids, trim(r for child in kids for r in inside[child]))

    root = _decompose(domains, boxes, costs, work, 0, 1, leaf, join, alternative)
    scores = [[0] * len(row) for row in costs]
    if not root:
        return None, scores
    minimum = inside[root][0][0]
    outside = [()] * len(graph)
    outside[root] = inside[1]

    def send(child, context):
        if outside[child]:
            work["merged"] += 1
        outside[child] = trim(outside[child] + context)

    for i in reversed(range(2, len(graph))):
        context = outside[i]
        if not context:
            continue
        kind, data = graph[i]
        if kind == "and":
            a, b = data
            send(a, combine(context, inside[b]))
            send(b, combine(context, inside[a]))
        elif kind == "or":
            for child in data:
                send(child, context)
        else:
            # A locally dominated row can still be the only carrier of a key.
            p, rows = data
            for c, mask in rows:
                _charge(work, "probes", len(context), 2_000_000)
                capacity = minimum + extra - c
                other = max((v for t, v in context if t <= capacity), default=0)
                volume = mask.bit_count() * other
                for b in bits(mask):
                    j = b.bit_length() - 1
                    scores[p][j] = max(scores[p][j], volume)
    return minimum, scores
