"""A hidden balanced schedule defeated by one quadratic preference."""


def _data(x):
    x = tuple(x)
    if len(x) < 3 or len(x) % 2 != 1 or any(type(v) is not int or v not in (0, 1) for v in x):
        raise ValueError("expected 2k+1 bits, k positive")
    return x, sum(x[:-1])-len(x)//2


def energy(x, target=None):
    """The last bit controls the exceptional schedule. None selects the base."""
    x, u = _data(x)
    if target is None:
        return (u*u-1)**2
    y = tuple(target)
    if len(x) != len(y)+1 or _data((*y, 1))[1]:
        raise ValueError("expected a balanced target")
    distance = sum(a != b for a, b in zip(x, y)) + 1-x[-1]
    return (u*u-1)*((len(x)+1)*u*u-distance)


def probe(x):
    """One pairwise tie score separates every added target from the base."""
    _, u = _data(x)
    return -u*u


def detectable(weights):
    """Only possibly exposed target under a unary query, with base-first ties.

    Each weight is the difference in local preference, one minus zero.
    This function returns None whenever no alternative can change the reply.
    """
    w = tuple(weights)
    if len(w) < 3 or len(w) % 2 != 1 or any(type(c) is not int for c in w):
        raise ValueError("expected 2k+1 integer weights")
    if 0 in w[:-1]:
        return None
    y = tuple(int(c > 0) for c in w[:-1])
    if sum(y) != len(w)//2:
        return None
    # The best base answer flips the least costly data bit and optimizes b.
    if min(map(abs, w[:-1])) + min(w[-1], 0) <= 0:
        return None
    return y


def _reply(choose, scores):
    x = tuple(choose(scores))
    if len(x) != len(scores) or any(type(a) is not int or not 0 <= a < len(row)
                                    for row, a in zip(scores, x)):
        raise ValueError("invalid reply")
    return x


def closure(sizes, choose):
    """Return (query count, membership test), assuming nonempty meet/join closure."""
    sizes = tuple(sizes)
    if any(type(n) is not int or n < 1 for n in sizes):
        raise ValueError("invalid domains")
    big = 1+sum(n-1 for n in sizes)
    negative = [tuple(-p for p in range(n)) for n in sizes]
    base = _reply(choose, negative)
    least = []
    calls = 1
    for i, n in enumerate(sizes):
        row = [base]*(base[i]+1)
        for k in range(base[i]+1, n):
            if row[-1] is None or row[-1][i] >= k:
                row.append(row[-1])
                continue
            scores = negative.copy()
            scores[i] = tuple(-p+big*(p >= k) for p in range(n))
            x = _reply(choose, scores)
            calls += 1
            row.append(x if x[i] >= k else None)
        least.append(row)

    def accepts(x):
        if len(x) != len(sizes):
            return False
        for row, a in zip(least, x):
            if type(a) is not int or not 0 <= a < len(row) or row[a] is None:
                return False
        return all(all(a <= b for a, b in zip(row[k], x)) for row, k in zip(least, x))

    return calls, accepts


def binary(sizes, choose):
    """Return (query count, membership test) for a nonempty binary network."""
    from itertools import combinations, product
    sizes = tuple(sizes)
    if any(type(n) is not int or n < 1 for n in sizes):
        raise ValueError("invalid domains")
    scopes = list(combinations(range(len(sizes)), min(len(sizes), 2)))
    seen = {g: set() for g in scopes}
    calls = 0
    for g in scopes:
        for t in product(*(range(sizes[i]) for i in g)):
            if t in seen[g]:
                continue
            pins = dict(zip(g, t))
            scores = [tuple(int(pins.get(i) == a) for a in range(n))
                      for i, n in enumerate(sizes)]
            x = _reply(choose, scores)
            calls += 1
            for h in scopes:
                seen[h].add(tuple(x[i] for i in h))

    def accepts(x):
        return (len(x) == len(sizes)
                and all(type(a) is int and 0 <= a < n for a, n in zip(x, sizes))
                and all(tuple(x[i] for i in g) in seen[g] for g in scopes))

    return calls, accepts
