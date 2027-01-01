"""Compile all ways to produce a specified target from linked edits."""

from collections import Counter, defaultdict
from dataclasses import dataclass

from choose import Choices


def _tree(bits):
    """Nonempty sequence of single-key bit flags, zero for a literal."""
    n = len(bits)
    pre, post = [0], [0]
    for x in bits:
        pre.append(pre[-1] | x)
    for x in reversed(bits):
        post.append(post[-1] | x)
    post.reverse()
    boundary = {}
    for i in range(n):
        seen = 0
        for j in range(i+1, n+1):
            seen |= bits[j-1]
            boundary[i, j] = seen & (pre[i] | post[j])
    minimum = {(i, i+1): 0 for i in range(n)}
    for size in range(2, n+1):
        for i in range(n+1-size):
            j = i + size
            minimum[i, j] = min(max(minimum[i, k], minimum[k, j],
                                     (boundary[i, k] | boundary[k, j]).bit_count())
                                for k in range(i+1, j))
    width = minimum[0, n]
    score = {(i, i+1): 0 for i in range(n)}
    cut = {}
    for size in range(2, n+1):
        for i in range(n+1-size):
            j = i + size
            if minimum[i, j] > width:
                continue
            options = []
            for k in range(i+1, j):
                w = (boundary[i, k] | boundary[k, j]).bit_count()
                if w <= width and (i, k) in score and (k, j) in score:
                    options.append((score[i, k] + score[k, j] + (1 << w), k))
            score[i, j], cut[i, j] = min(options)
    return width, score[0, n], boundary, cut


@dataclass(frozen=True)
class Target:
    choices: Choices
    root: int
    minimum_root: int
    count: int
    minimum_count: int
    price: int
    enabled: frozenset
    width: int


@dataclass(frozen=True)
class _Value:
    node: int
    best: int
    count: int
    ties: int
    cost: int
    mask: int


def compile_target(stages, target, costs, *, work=None, max_width=None):
    """Return a Target or None if unreachable. Costs declare the tie order."""
    if work is None:
        work = Counter()
    plan = tuple(tuple(s) for s in stages) or (((),),)
    word = tuple(target)
    if any(len(s) not in (1, 3) for s in plan):
        raise ValueError("invalid stage")
    if ({s[0] for s in plan if len(s) == 3} != costs.keys()
            or any(type(c) is not int for c in costs.values())):
        raise ValueError("expected one integer cost per key")
    flags = {x: 1 << j for j, x in enumerate(costs)}
    bits = [flags[s[0]] if len(s) == 3 else 0 for s in plan]
    arms = [tuple(map(tuple, s[1:] if b else s)) for s, b in zip(plan, bits)]
    lo, hi = [0], [0]
    for group in arms:
        lo.append(lo[-1] + min(map(len, group)))
        hi.append(hi[-1] + max(map(len, group)))
    if not lo[-1] <= len(word) <= hi[-1]:
        return None
    width, score, boundary, cut = _tree(bits)
    work.update(width=width, score=score)
    if max_width is not None and width > max_width:
        raise OverflowError("join width exceeds limit")
    circuit = Choices()
    leaf_cache = {}
    products = {}

    def enabled(mask):
        return frozenset(i for i, f in flags.items() if f & mask)

    def leaf(scope, mask):
        if (scope, mask) not in leaf_cache:
            on = enabled(mask)
            j = circuit.leaf(enabled(scope), on)
            leaf_cache[scope, mask] = _Value(j, j, 1, 1, sum(costs[i] for i in on), mask)
        return leaf_cache[scope, mask]

    unit = leaf(0, 0)

    def join(a, b):
        if a == unit.node or b == unit.node:
            return b if a == unit.node else a
        if (a, b) not in products:
            products[a, b] = circuit.both(a, b)
        return products[a, b]

    def both(x, y):
        return _Value(join(x.node, y.node), join(x.best, y.best), x.count*y.count,
                      x.ties*y.ties, x.cost+y.cost, x.mask | y.mask)

    def union(rows):
        if len(rows) == 1:
            return rows[0]
        cost = min(r.cost for r in rows)
        best = [r for r in rows if r.cost == cost]
        node = circuit.either(*(r.node for r in rows))
        selected = tuple(r.best for r in best)
        if len(selected) == 1:
            opt = selected[0]
        elif len(best) == len(rows) and all(r.node == r.best for r in rows):
            opt = node
        else:
            opt = circuit.either(*selected)
        return _Value(node, opt, sum(r.count for r in rows), sum(r.ties for r in best),
                      cost, min(r.mask for r in best))

    def bounds(i):
        return max(lo[i], len(word)-hi[-1]+hi[i]), min(hi[i], len(word)-lo[-1]+lo[i])

    n = len(plan)
    pending = [(0, n)]
    order = []
    while pending:
        i, j = pending.pop()
        order.append((i, j))
        if j > i+1:
            k = cut[i, j]
            pending.extend([(i, k), (k, j)])
    tables = {}
    for i, j in reversed(order):
        outer = boundary[i, j]
        rows = defaultdict(list)
        if i+1 == j:
            start, end = bounds(i)
            low, high = bounds(j)
            for b, arm in enumerate(arms[i]):
                active = bits[i] if b else 0
                for p in range(max(start, low-len(arm)), min(end, high-len(arm))+1):
                    work['matches'] += 1
                    t = p + len(arm)
                    if word[p:t] == arm:
                        rows[p, t, active & outer].append(leaf(bits[i] & ~outer, active & ~outer))
        else:
            k = cut[i, j]
            common = boundary[i, k] & boundary[k, j]
            close = common & ~outer
            index = defaultdict(list)
            for (mid, t, mask), y in tables.pop((k, j)).items():
                index[mid, mask & common].append((t, mask, y))
            for (p, mid, mask), x in tables.pop((i, k)).items():
                for t, other, y in index.get((mid, mask & common), ()):
                    work['joins'] += 1
                    val = both(both(x, y), leaf(close, close & mask))
                    rows[p, t, outer & (mask | other)].append(val)
        tables[i, j] = {key: union(group) for key, group in rows.items()}
        work['entries'] += len(rows)
        if not rows:
            return None
    result = tables[0, n][0, len(word), 0]
    work['nodes'] += len(circuit.nodes)
    return Target(circuit, result.node, result.best, result.count, result.ties,
                  result.cost, enabled(result.mask), width)
