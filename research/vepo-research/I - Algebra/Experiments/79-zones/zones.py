"""Minimum storage in prescribed decision order, allowing arbitrary rereads."""

from collections import Counter, defaultdict


def _winner(a, b):
    return b if a is None or (b is not None and b[0] < a[0]) else a


def _prefix(a, b):
    i = 0
    while i < min(len(a), len(b)) and a[i] == b[i]:
        i += 1
    return a[:i]


def _contexts(plan, reverse):
    shared = ()
    for _, a, b in (reversed(plan) if reverse else plan):
        yield shared if reverse else shared[::-1]
        if not reverse:
            a, b = a[::-1], b[::-1]
        shared = _prefix(a + shared, b + shared)


def _layer(name, a, b, stop, incoming, fixed, test, price, remaining, work):
    # Cost relative to storing twice the expected output weight.
    starts = {(i, i): s for i, s in incoming.items()}
    stop += len(_prefix(a[:len(a) - stop][::-1], b[:len(b) - stop][::-1]))
    ends = {(len(a) - stop + j, len(b) - stop + j): j for j in range(stop + 1)}
    events = set(starts) | set(ends)
    columns = defaultdict(list)
    for j, token in enumerate(b):
        columns[token].append(j)
    hits = sum(len(columns[token]) for token in a)
    positions = len(starts) + len(ends)
    if hits + positions > remaining:
        raise OverflowError('alignment event limit exceeded')
    work['matches'] += hits
    work['cuts'] += positions
    for i, token in enumerate(a):
        for j in columns[token]:
            events.add((i, j))
            events.add((i + 1, j + 1))

    # Contributors are starts and completed fixed runs. One test can
    # jump from any dominated contributor, consuming either row or both.
    tree = [None] * (len(b) + 2)
    run = {}
    outgoing = {}
    for i, j in sorted(events):
        cont = run.pop((i, j), None)
        here = _winner(starts.get((i, j)), cont)
        pos, best = j + 1, None
        while pos:
            best = _winner(best, tree[pos])
            pos -= pos & -pos
            work['visits'] += 1
        reach = here
        if best is not None:
            value, prev, u, v = best
            jump = (value + test, (prev, name, a, b, u, v, i, j))
            reach = _winner(reach, jump)
        if here is not None:
            point = (*here, i, j)
            pos = j + 1
            while pos < len(tree):
                tree[pos] = _winner(tree[pos], point)
                pos += pos & -pos
                work['visits'] += 1
        if reach is None:
            continue
        if (i, j) in ends:
            outgoing[ends[i, j]] = reach
        if i < len(a) and j < len(b) and a[i] == b[j]:
            value, prev = _winner(cont, (reach[0] + fixed, reach[1]))
            run[i + 1, j + 1] = value - price[a[i]], (prev, a[i])
    return outgoing, remaining - hits - positions


def _trace(link):
    out = []
    while link:
        if len(link) == 2:
            word = []
            while link and len(link) == 2:
                link, token = link
                word.append(token)
            out.append((tuple(reversed(word)),))
        else:
            link, name, a, b, u, v, i, j = link
            out.append((name, a[u:i], b[v:j]))
    return tuple(reversed(out))


def optimize_zones(regions, header=1, *, extra=0, token_cost=None,
                   max_events=200_000, work=None):
    """Return a cheapest plan whose decision indices are nondecreasing.

    Each input is (distinct_name, zero_word, one_word). Output stages
    may also be literals (word,). Charge header per stage, extra per test
    and positive integer token costs (default one) in all stored words.
    Bound the total number of matching pairs and boundary positions.
    """
    if (type(header) is not int or header < 0 or type(extra) is not int
            or extra < 0 or type(max_events) is not int or max_events < 1):
        raise ValueError('invalid cost or limit')
    if work is None:
        work = Counter()
    names, plan, price = set(), [], {}
    for name, zero, one in regions:
        if name in names:
            raise ValueError('expected distinct names')
        names.add(name)
        a, b = tuple(zero), tuple(one)
        plan.append((name, a, b))
        for t in a + b:
            if t not in price:
                w = 1 if token_cost is None else token_cost(t)
                if type(w) is not int or w < 1:
                    raise ValueError('invalid token price')
                price[t] = w
    if not plan:
        return ()
    remaining = max_events
    rights = []
    for word in _contexts(plan, True):
        remaining -= len(word) + 1
        if remaining < 0:
            raise OverflowError('alignment event limit exceeded')
        rights.append(word)
    frontier = {0: (0, None)}
    remaining = max_events
    for (name, a, b), left in zip(plan, _contexts(plan, False)):
        right = rights.pop()
        frontier, remaining = _layer(
            name, left + a + right, left + b + right, len(right),
            frontier, header, header + extra, price, remaining, work)
    return _trace(frontier[max(frontier)][1])
