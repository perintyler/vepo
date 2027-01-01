"""Two-batch orders and witnesses for the cost of discarding order history."""
from itertools import permutations
from math import factorial

from progress import _bits


def blocks(order, split, deadlines):
    """A permutation of releases, a split size and deadline order within each batch."""
    n = len(order)
    if not 1 <= split <= n or sorted(order) != list(range(n)):
        raise ValueError("bad releases or split")
    if (sorted(deadlines) != sorted(order)
            or set(deadlines[:split]) != set(order[:split])):
        raise ValueError("deadline outside batch")
    for part in (slice(0, split), slice(split, n)):
        yield from order[part]
        for i in deadlines[part]:
            yield n + i


def distribution(n):
    """All paths with multiplicity, common denominator n * (n!)^2."""
    if not 1 <= n <= 4:
        raise ValueError("enumeration range 1..4")
    for k in range(1, n+1):
        weight = factorial(n)//(factorial(k)*factorial(n-k))
        for x in permutations(range(n)):
            for a in permutations(x[:k]):
                for b in permutations(x[k:]):
                    yield tuple(blocks(x, k, a+b)), weight


def grants(n, state):
    """Attain the static optimum in expectation. All x and y orders are safe."""
    all_x = (1 << n)-1
    x = state & all_x
    y = state >> n
    return x if x == all_x else x & y


def private_pairs(down, tests):
    """Greedily extract a lower-bound witness in a sender projection."""
    pairs = []
    support = marked = 0
    for t in tests:
        if marked & t.need:
            continue
        frontier = t.need
        for i in _bits(t.need):
            frontier &= ~(down[i] ^ (1 << i))
        c = t.direct & ~support
        d = frontier & ~t.direct & ~support
        if c and d:
            u, v = c & -c, d & -d
            marked |= u | v
            support |= t.need
            pairs.append((t.job, u.bit_length()-1, v.bit_length()-1))
    return pairs
