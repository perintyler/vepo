"""Exact optimization of linked conditional word plans by prefix search."""

from collections import Counter
from heapq import heappop, heappush
from itertools import count

from once import _emit


def _alignment(a, b, weight, fixed, test, projection):
    # Costs doubled, for continuing fixed text, continuing a test, or fresh.
    # A single-bit projection charges only its premium over expected output.
    if projection:
        fixed = 0
    scale = 1 if projection else 2
    m, n = len(a), len(b)
    matrix = [[None] * (n + 1) for _ in range(m + 1)]
    matrix[m][n] = (0, 0, 0)
    for i in range(m, -1, -1):
        for j in range(n, -1, -1):
            if i == m and j == n:
                continue
            use = None
            if i < m:
                use = scale * weight[a[i]] + matrix[i + 1][j][1]
            if j < n:
                y = scale * weight[b[j]] + matrix[i][j + 1][1]
                use = y if use is None else min(use, y)
            new = use + 2 * test
            if i < m and j < n and a[i] == b[j]:
                same = matrix[i + 1][j + 1][0]
                if not projection:
                    same += 2 * weight[a[i]]
                other = same + 2 * fixed
                matrix[i][j] = min(same, new), min(other, use), min(other, new)
            else:
                matrix[i][j] = new, use, new
    return matrix


def _bounds(rows, k, weight, fixed, test, strategy, limit, work):
    size = len(rows)
    used = 0

    def table(i, j, projection):
        nonlocal used
        used += (len(rows[i]) + 1) * (len(rows[j]) + 1)
        if used > limit:
            raise OverflowError('pair cell limit exceeded')
        return _alignment(rows[i], rows[j], weight, fixed, test, projection)

    complementary = []
    if strategy in ('both', 'complement'):
        for i in range(size // 2):
            j = size - 1 - i
            complementary.append((i, j, table(i, j, False)))
    singles = []
    suffixes = []
    if strategy in ('both', 'edges'):
        for w in rows:
            total = [0] * (len(w) + 1)
            for j in reversed(range(len(w))):
                total[j] = total[j + 1] + weight[w[j]]
            suffixes.append(total)
        for bit in range(k):
            mask = 1 << bit
            group = []
            for i in range(size):
                if not i & mask:
                    group.append((i, i | mask, table(i, i | mask, True)))
            singles.append(group)
    work['cells'] += used

    def bound(p, last):
        value = 0
        if singles:
            value = 2 * sum(v[j] for v, j in zip(suffixes, p)) // size
            for bit, group in enumerate(singles):
                state = int(last == bit)
                value += max(d[p[i]][p[j]][state] for i, j, d in group)
        if complementary:
            state = 2 if last == -2 else int(last != -1)
            for i, j, d in complementary:
                value = max(value, d[p[i]][p[j]][state])
        return value

    return bound


def _unwind(parent, state, names):
    events = []
    while state in parent:
        prev, bit, token = parent[state]
        events.append((state[1], bit, token))
        state = prev
    last = -2
    groups = []
    for mode, bit, token in reversed(events):
        if mode != last:
            groups.append((mode, [], []))
            last = mode
        groups[-1][1 + bit].append(token)
    return tuple((tuple(a),) if mode < 0 else (names[mode], tuple(a), tuple(b))
                 for mode, a, b in groups)


def _solve(rows, names, weight, header, test, strategy, max_cells, max_states, work):
    size, k = len(rows), len(names)
    bound = _bounds(rows, k, weight, header, test, strategy, max_cells, work)
    choices = [(-1, 0, tuple(range(size)))]
    for i in range(k):
        for v in (0, 1):
            choices.append((i, v, tuple(j for j in range(size) if (j >> i) & 1 == v)))
    start = (0,) * size, -2
    goal = tuple(map(len, rows))
    serial = count()
    first = bound(*start)
    work['initial_bound_twice'] += first
    heap = [(first, 0, next(serial), start)]
    best = {start: 0}
    parent = {}
    work['reached'] += 1
    while heap:
        _, neg_cost, _, state = heappop(heap)
        p, last = state
        if best[state] != -neg_cost:
            continue
        if p == goal:
            work['cost'] -= neg_cost
            return _unwind(parent, state, names)
        work['expanded'] += 1
        for mode, bit, group in choices:
            i = group[0]
            if p[i] == goal[i]:
                continue
            t = rows[i][p[i]]
            if any(p[j] == goal[j] or rows[j][p[j]] != t for j in group):
                continue
            q = list(p)
            for j in group:
                q[j] += 1
            new = tuple(q), mode
            cost = -neg_cost + weight[t]
            if mode != last:
                cost += header if mode < 0 else test
            if new in best and cost >= best[new]:
                continue
            if new not in best:
                if len(best) >= max_states:
                    raise OverflowError('prefix state limit exceeded')
                work['reached'] += 1
            best[new] = cost
            parent[new] = state, bit, t
            heappush(heap, (2 * cost + bound(*new), -cost, next(serial), new))
    raise ValueError('no linked realization')


def optimize_linked(stages, header=1, *, extra=0, token_cost=None, strategy='both',
                    max_rows=64, max_tokens=100_000, max_cells=500_000,
                    max_states=100_000, work=None):
    """Return an exact minimum-cost linked plan with repeated names allowed.

    Charge header per stage, extra per named stage and positive integer
    weights per stored token. Uses the stage format of linked_difference.
    Overflow is inconclusive. Search may be exponential in the name count.
    """
    if any(type(c) is not int or c < 1 for c in
           (header, max_rows, max_tokens, max_cells, max_states)):
        raise ValueError('expected positive integer header and limits')
    if type(extra) is not int or extra < 0:
        raise ValueError('expected nonnegative integer test surcharge')
    if strategy not in ('edges', 'complement', 'both', 'zero'):
        raise ValueError('invalid lower bound')
    if work is None:
        work = Counter()
    plan, names, weight = [], {}, {}
    upper = 0
    for stage in stages:
        g = tuple(stage)
        if len(g) == 1:
            words = (tuple(g[0]),)
            plan.append(words)
        elif len(g) == 3:
            names[g[0]] = None
            words = tuple(map(tuple, g[1:]))
            plan.append((g[0], *words))
        else:
            raise ValueError('expected (word,) or (name, zero_word, one_word)')
        upper += max(map(len, words))
        for word in words:
            for token in word:
                if token not in weight:
                    price = 1 if token_cost is None else token_cost(token)
                    if type(price) is not int or price < 1:
                        raise ValueError('expected positive integer token cost')
                    weight[token] = price
    size = 1 << len(names)
    if size > max_rows or size * upper > max_tokens:
        raise OverflowError('assignment or token limit exceeded')
    names = tuple(names)
    rows = [_emit(plan, {v for i, v in enumerate(names) if x & (1 << i)}) for x in range(size)]
    return _solve(rows, names, weight, header, header + extra, strategy, max_cells, max_states, work)
