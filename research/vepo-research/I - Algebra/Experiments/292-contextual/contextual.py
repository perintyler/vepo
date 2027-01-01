"""Contextual distinguishers for the projection of bounded-round work profiles."""
from itertools import product

from pooled import join, profiles, project


def selectors(depth):
    """Small total-function examples. Use the symbolic law for larger depths."""
    if type(depth) is not int or depth not in (2, 3):
        raise ValueError("literal tables limited to depths two and three")

    def table(tree):
        n = 2**depth - 1 if tree else depth
        rows = []
        for bits in product(range(2), repeat=n+2):
            x, y = 1-bits[0], 1-bits[1]
            z = bits[2:]
            if tree:
                i = 0
                for _ in range(depth-1):
                    i = 2*i + 1 + z[i]
                h = z[i]
            else:
                h = sum(z) % 2
            rows.append((bool(x if h else y), x, y, *z))
        return tuple(rows)

    return table(False), table(True), ((True, 1, 0), (True, 1, 1),
                                      (True, 0, 1), (False, 0, 0))


def distinguish(left, right, context, rounds):
    """Return the cheapest observable symmetric difference, if any."""
    a, b, c = (profiles(x, rounds) for x in (left, right, context))
    if project(a) != project(b):
        raise ValueError("already distinct")
    x, y = project(join(a, c)), project(join(b, c))
    for w, e in sorted(set(x) | set(y)):
        first = any(u <= w and v <= e for u, v in x)
        second = any(u <= w and v <= e for u, v in y)
        if first != second:
            return w, e, first, second
    return None


def sweep(points, bound):
    """Observe the frontier after each positive first-coordinate offset.

    Add OR of offset+1 fresh bits, designated first bit true. Undo its unit cost
    per coordinate, keeping the offset on the first coordinate.
    """
    return tuple(project(((p[0]+offset, *p[1:]) for p in points))
                 for offset in range(bound+1))
