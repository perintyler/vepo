"""Find undetectable changes over bounded integer alphabets."""

from itertools import product


def _two_sat(choices, forbidden):
    # Literal 2*i+b states that variable i chose option b.
    n = 2 * len(choices)
    adj, rev = [[] for _ in range(n)], [[] for _ in range(n)]
    for x, y in forbidden:
        for a, b in ((x, y ^ 1), (y, x ^ 1)):
            adj[a].append(b)
            rev[b].append(a)
    order, seen = [], set()
    for i in range(n):
        stack = [i]
        while stack:
            v = stack.pop()
            if v < 0:
                order.append(~v)
            elif v not in seen:
                seen.add(v)
                stack.append(~v)
                stack.extend(adj[v])
    component = [-1] * n
    for k, i in enumerate(reversed(order)):
        stack = [i]
        while stack:
            v = stack.pop()
            if component[v] < 0:
                component[v] = k
                stack.extend(rev[v])
    result = []
    for i, options in enumerate(choices):
        a, b = component[2*i:2*i+2]
        if a == b:
            return None
        result.append(options[int(a < b)])
    return result


def _base(blocks, count, shifts, weak, q):
    domain = [set(range(q)) for _ in range(count)]
    for b, d in zip(blocks, shifts):
        domain[b].intersection_update(range(-d, q-d))
    constraints = []
    for i, j in weak:
        x, y = shifts[i], shifts[j]
        if x == y:
            continue
        a, b = blocks[i], blocks[j]
        if a == b:
            return None
        constraints.append((a, b, x-y))
        if q == 3:
            if x == 0:
                domain[a] &= {0, 2} if abs(y) == 1 else {1}
            if y == 0:
                domain[b] &= {0, 2} if abs(x) == 1 else {1}
    if not all(domain):
        return None
    if q > 3:
        for values in product(*(sorted(s) for s in domain)):
            if all(values[b] - values[a] not in (0, d) for a, b, d in constraints):
                return values
        return None
    # Unrestricted ternary blocks participate in no active constraints.
    choices = [(min(s), max(s)) for s in domain]
    forbidden = ((2*a+i, 2*b+j)
                 for a, b, d in constraints
                 for i, x in enumerate(choices[a])
                 for j, y in enumerate(choices[b]) if y-x in (0, d))
    return _two_sat(choices, forbidden)


def _components(n, edges):
    graph = [[] for _ in range(n)]
    for a, b in edges:
        graph[a].append(b)
        graph[b].append(a)
    ids = [-1] * n
    count = 0
    for i in range(n):
        if ids[i] >= 0:
            continue
        stack = [i]
        while stack:
            a = stack.pop()
            if ids[a] < 0:
                ids[a] = count
                stack.extend(graph[a])
        count += 1
    return ids, count


def collision(blocks, strong, weak, q):
    """Return a passing and failing filling with identical probes or None.

    blocks[i] labels the required block of position i. Signed differences
    on strong and Boolean equalities on weak. Alphabet range(q).
    """
    if type(q) is not int or q <= 0:
        raise ValueError("invalid alphabet size")
    names = {}
    blocks = [names.setdefault(b, len(names)) for b in blocks]
    n = len(blocks)
    strong, weak = tuple(map(tuple, strong)), tuple(map(tuple, weak))
    for i, j in strong + weak:
        if any(type(x) is not int or not 0 <= x < n for x in (i, j)):
            raise ValueError("invalid position")
    if q == 1:
        return None
    ids, c = _components(n, strong + weak if q == 2 else strong)
    anchor = {}
    split = [(i, anchor.setdefault(b, i)) for i, b in enumerate(blocks)]
    split = [(i, j) for i, j in split if ids[i] != ids[j]]
    if not split:
        return None
    if q == 2:
        target = ids[split[0][0]]
        return (0,) * n, tuple(int(i == target) for i in ids)
    for shift in product(range(1-q, q), repeat=c):
        if not any(shift[ids[i]] != shift[ids[j]] for i, j in split):
            continue
        ds = [shift[i] for i in ids]
        values = _base(blocks, len(names), ds, weak, q)
        if values is not None:
            x = tuple(values[i] for i in blocks)
            return x, tuple(v+d for v, d in zip(x, ds))
    return None


def rows(n, arcs, q):
    """Special two-row collision. Return both fillings in row-major order."""
    if type(n) is not int or n < 1 or type(q) is not int or q < 2:
        raise ValueError("invalid size")
    arcs = tuple(map(tuple, arcs))
    starts, ends = set(), set()
    for i, j in arcs:
        if any(type(x) is not int or not 0 <= x < n for x in (i, j)):
            raise ValueError("invalid position")
        starts.add(i)
        ends.add(j)
    if q <= 3:
        if starts & ends or (q == 2 and arcs):
            return None
        colors = tuple(int(i in starts) for i in range(n))
    else:
        colors = next((v for v in product(range(q-1), repeat=n)
                       if all(v[j]-v[i] not in (0, 1) for i, j in arcs)), None)
        if colors is None:
            return None
    return colors + colors, tuple(x+1 for x in colors) + colors
