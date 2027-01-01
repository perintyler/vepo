from ordinal_diagram import *
def protected(V, C, order, Q, w):
    """Return factors on query variables."""
    rank = {i: k for k, i in enumerate(order)}
    require(len(rank) == len(order) == len(V) and set(rank) == V)
    require(len(order) < 10 ** 6)
    f = Diagram(w)
    pool = defaultdict(list)
    for c in C:
        require(c and len({abs(x) for x in c}) == len(c))
        z = ZERO
        for x in sorted(c, key=lambda i: -rank[abs(i)]):
            v = rank[abs(x)]
            z = f.mk(v, z, ONE) if x > 0 else f.mk(v, ONE, z)
        scope = frozenset((abs(i) for i in c))
        pool[min(scope, key=rank.get)].append((scope, z))
    total = 1
    nextgc = 65000
    for j, v in enumerate(order):
        if v in Q:break
        w['step'] = j
        batch = pool.pop(v, [])
        value = ONE
        scope = set()
        for s, z in sorted(batch, key=lambda p: len(p[0])):
            value = f.apply(True, value, z)
            scope.update(s)
        scope.discard(v)
        value = f.remove(value, j)
        if scope:
            pool[min(scope, key=rank.get)].append((frozenset(scope), value))
        else:
            require(value[1] == 0)
            total *= value[0]
        if len(f.nodes) > nextgc or len(f.memo) > 120000:
            f.collect(pool)
            nextgc = min(199000, len(f.nodes) + 65000)
    assert pool.keys()<=Q
    return total,f,[edge for rows in pool.values()for _,edge in rows]
