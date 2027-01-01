"""Peak functions of three demand weights on the closed probability triangle."""

from fractions import Fraction
from itertools import combinations

from migration_check import require


AXES = ((1, 0, 0), (0, 1, 0), (0, 0, 1))


def dominates(a, b):
    return all(x >= y for x, y in zip(a, b, strict=True))


def append_point(label, v):
    if any(dominates(a, v) for a in label):
        return label
    return tuple(sorted([a for a in label if not dominates(v, a)]+[v]))


def cheaper(left, right):
    return all(any(dominates(a, b) for a in right) for b in left)


def below_edge(u, v, z):
    """Some convex combination of u and v is at least z in each coordinate."""
    lo, hi = 0, 1
    for x, y, value in zip(u, v, z, strict=True):
        if max(x, y) < value:
            return False
        if min(x, y) >= value:
            continue
        if x > y:
            lo = max(lo, Fraction(value-y, x-y))
        else:
            hi = min(hi, Fraction(value-y, x-y))
    return lo <= hi


def dot(p, v):
    return sum(x*y for x, y in zip(p, v, strict=True))


def difference(a, b):
    return tuple(x-y for x, y in zip(a, b, strict=True))


def intersection(a, b):
    p = tuple(a[i-2]*b[i-1]-a[i-1]*b[i-2] for i in range(3))
    if max(p) <= 0:
        p = tuple(-x for x in p)
    return p if min(p) >= 0 and sum(p) else None


def robust(labels, work):
    """Minimax over the complete representative list before menu reduction."""
    pts = set(AXES)
    for label in labels:
        for v in label:
            lines = list(AXES)+[difference(v, b) for b in label if b > v]
            for a, b in combinations(lines, 2):
                work.charge("vertices", 1, 2_000_000)
                p = intersection(a, b)
                if p:
                    pts.add(p)
                    if len(pts) > 200_000:
                        raise OverflowError("too many regret witnesses")
    work.charge("forms", len(pts)*sum(map(len, labels)))
    worst = [(-1, None) for _ in labels]
    for p in pts:
        scores = [max(dot(p, v) for v in label) for label in labels]
        best = min(scores)
        for i, score in enumerate(scores):
            worst[i] = max(worst[i], (Fraction(score-best, sum(p)), p))
    index = min(range(len(labels)), key=lambda i: worst[i][0])
    gap, p = worst[index]
    return index, [gap.numerator, gap.denominator], list(p)


def samples(v, vectors, work):
    """Compare against v inside every open cell by infinitesimal displacements."""
    lines = set(AXES)
    lines.update(difference(v, y) for y in vectors if v != y)
    work.charge("intersections", len(lines)**2)
    for a in sorted(lines):
        points = set()
        for b in lines:
            p = intersection(a, b)
            if p:
                points.add(tuple(Fraction(z, sum(p)) for z in p))
        points = sorted(points)
        direction = tuple(3*x-sum(a) for x in a)
        for x, y in zip(points, points[1:]):
            p = tuple(s+t for s, t in zip(x, y))
            for sign in (-1, 1):
                delta = tuple(sign*z for z in direction)
                if any(s == 0 and u <= 0 for s, u in zip(p, delta)):
                    continue
                work.charge("samples", 1, 200_000)
                work.charge("forms", len(vectors))
                yield {z: (dot(p, z), dot(delta, z)) for z in vectors}


def minimum_menu(labels, work):
    vectors = {v for label in labels for v in label}
    hits = set()
    for v in sorted(vectors):
        for values in samples(v, vectors, work):
            z = values[v]
            require(all(values[u] != z for u in vectors if u != v))
            work.charge("lookups", sum(map(len, labels)))
            costs = [max(values[u] for u in label) for label in labels]
            if z == min(costs):
                hits.add(sum(1 << i for i, cost in enumerate(costs) if cost == z))
    require(hits)
    forced = sum(m for m in hits if m.bit_count() == 1)
    options = [i for i in range(len(labels)) if not forced >> i & 1]
    for size in range(len(options)+1):
        for extra in combinations(options, size):
            work.charge("trials", 1, 2_000_000)
            work.charge("hits", len(hits))
            mask = forced | sum(1 << i for i in extra)
            if all(m & mask for m in hits):
                return [i for i in range(len(labels)) if mask >> i & 1]
    raise ArithmeticError("empty workload cover")
