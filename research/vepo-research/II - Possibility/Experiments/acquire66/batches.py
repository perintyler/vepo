"""Robust acquisition of sorted per-file prefixes, with selection after failures."""

from functools import cache


def batches(rows, budget, target, failures, work):
    """Return (minimum counts or None, number of accepted prefix vectors).

    Each row is (free prices, optional prices) sorted in ascending order.
    Prices are nonnegative integer increments over the per-file minimum.
    The result counts vectors, not all possible labeled batches.
    """
    if type(failures) is not int or not 0 <= failures <= 2:
        raise ValueError("expected 0..2 failures")
    if type(target) is not int or target < 1:
        raise ValueError("positive target required")
    if len(rows) > 32 or type(budget) is not int or not 0 <= budget <= 32:
        raise ValueError("expected up to 32 files and 0..32 edits")
    width = failures + 1
    nodes = [(), ()]  # false, true
    unique = {}
    tables = []
    upper = [[1] * (budget + 1)]
    for free, paid in reversed(rows):
        if not 1 <= len(free) + len(paid) <= 16:
            raise ValueError("expected 1..16 options")
        for row in (free, paid):
            if any(type(x) is not int or x < 0 for x in row) or sorted(row) != list(row):
                raise ValueError("prices must be sorted nonnegative integers")
        prices = sorted(set(free) | set(paid))
        choices = []
        for k in range(len(paid) + 1):
            for j in range(width):
                # The worst j failures leave paid[j:k]. Increasing a price
                # cap matters only when it increases the available count.
                live = tuple(free) + tuple(paid[j:k])
                options = []
                for c in prices:
                    x = sum(t <= c for t in live)
                    if x and (not options or x > options[-1][1]):
                        options.append((c, x))
                choices.append(tuple(options))
        tables.append(choices)
        best = upper[-1]
        full = choices[-width]
        upper.append([max((x * best[e - c] for c, x in full if c <= e), default=0)
                      for e in range(budget + 1)])
    tables.reverse()
    upper.reverse()

    def charge(key, n, limit):
        work[key] += n
        if work[key] > limit:
            raise OverflowError(key)

    def node(i, children, kind):
        edges = tuple(children)
        if not any(edges):
            return 0
        if all(child == 1 for child in edges):
            return 1
        key = kind, i, edges
        if key not in unique:
            charge("nodes", 1, 180_000)
            charge("edges", len(edges), 2_500_000)
            work[kind] += 1
            unique[key] = len(nodes)
            nodes.append(edges)
        return unique[key]

    @cache
    def compile_at(i, front):
        # Each label allows a different allocation of earlier file prices.
        # Preserve this disjunction until the complete outcome is known.
        charge("compiled", 1, 150_000)
        charge("labels", len(front), 1_000_000)
        if not front:
            return 0
        if i == len(rows):
            return int(any(v <= 1 for e, v in front))

        @cache
        def transition(options):
            charge("advances", 1, 2_500_000)
            charge("pairs", len(front) * len(options), 5_000_000)
            best = {}
            for e, v in front:
                for c, x in options:
                    if c > e:
                        break
                    need = (v + x - 1) // x
                    if upper[i + 1][e - c] >= need and best.get(e - c, target + 1) > need:
                        best[e - c] = need
            out = []
            for e in sorted(best, reverse=True):
                if not out or best[e] < out[-1][1]:
                    out.append((e, best[e]))
            return compile_at(i + 1, tuple(out))

        try:
            return node(i, map(transition, tables[i]), "paired")
        finally:
            transition.cache_clear()

    @cache
    def meet(i, a, b):
        if not a or not b:
            return 0
        if a == b or b == 1:
            return a
        if a == 1:
            return b
        charge("intersections", 1, 250_000)
        pairs = zip(nodes[a], nodes[b], strict=True)
        return node(i, (meet(i + 1, min(x, y), max(x, y)) for x, y in pairs), "batch")

    @cache
    def robust(i, u, f):
        if u < 2:
            return u
        charge("quantified", 1, 500_000)
        out = []
        for k in range(len(rows[i][1]) + 1):
            # All failure counts must allow the SAME suffix purchases.
            r = 1
            for j in range(min(k, f) + 1):
                v = robust(i + 1, nodes[u][k * width + j], f - j)
                r = meet(i + 1, min(r, v), max(r, v))
                if not r:
                    break
            out.append(r)
        return node(i, out, "batch")

    @cache
    def best_batch(i, u):
        if not u:
            return None, 0
        if i == len(rows):
            return (), 1
        if u == 1:
            tail, count = best_batch(i + 1, 1)
            return (0,) + tail, (1 + len(rows[i][1])) * count
        options = []
        total = 0
        for k, child in enumerate(nodes[u]):
            tail, count = best_batch(i + 1, child)
            if count:
                total += count
                options.append((k,) + tail)
        return min(options, key=sum, default=None), total

    try:
        root = compile_at(0, ((budget, target),))
        compile_at.cache_clear()
        return best_batch(0, robust(0, root, failures))
    finally:
        for fn in (compile_at, meet, robust, best_batch):
            fn.cache_clear()
