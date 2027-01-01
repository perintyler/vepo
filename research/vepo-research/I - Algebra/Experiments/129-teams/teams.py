"""Factor the minimizer relation of a finite pairwise cost into autonomous teams."""

from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from math import lcm


def _add(v, w, a):
    for i, b in w.items():
        u = v.get(i, 0)+a*b
        if u:
            v[i] = u
        else:
            v.pop(i, None)


def _insert(rows, vector):
    for pivot, row in rows.items():
        if pivot in vector:
            _add(vector, row, -vector[pivot])
    if not vector:
        return False
    pivot = min(vector)
    scale = Fraction(1, vector[pivot])
    vector = {i: a*scale for i, a in vector.items()}
    for row in rows.values():
        if pivot in row:
            _add(row, vector, -row[pivot])
    rows[pivot] = vector
    return True


def _separator(rows, coords):
    # Integer normals to the current span, packed into one linear functional.
    normals = {c: {c: 1} for c in coords if c not in rows}
    for p, row in rows.items():
        for c, v in row.items():
            if c != p:
                normals[c][p] = -v
    digits = []
    for normal in normals.values():
        scale = lcm(*(a.denominator for a in normal.values()))
        digits.append({c: int(v*scale) for c, v in normal.items()})
    radix = 1+2*max((sum(map(abs, d.values())) for d in digits), default=0)
    score, w = {}, 1
    for digit in digits:
        _add(score, digit, w)
        w *= radix
    return score


def _span(sizes, choose):
    coords = [(i, p) for i, n in enumerate(sizes) for p in range(n)]
    calls = bits = 0

    def query(weights, sign=1):
        nonlocal calls, bits
        calls += 1
        bits = max(bits, max((abs(v).bit_length() for v in weights.values()), default=0))
        scores = tuple(tuple(sign*weights.get((i, p), 0) for p in range(n))
                       for i, n in enumerate(sizes))
        x = tuple(choose(scores))
        if len(x) != len(sizes) or any(type(a) is not int or not 0 <= a < n
                                       for a, n in zip(x, sizes)):
            raise ValueError("invalid oracle labels")
        return {c: 1 for c in enumerate(x)}

    origin = query({})
    rows = {}
    while True:
        weights = _separator(rows, coords)
        for sign in (1, -1):
            v = query(weights, sign)
            _add(v, origin, -1)
            if _insert(rows, v):
                break
        else:
            return rows, calls, bits


@dataclass(frozen=True)
class Teams:
    blocks: tuple
    affine: tuple
    rank: int
    calls: int
    bits: int


def factor(sizes, pairs, choose):
    """Return the finest partition whose winner projections combine freely.

    Domains are range(size). Each pair (i,j,table) is an additive cost
    term with i<j. Include every pair term, with hard constraints encoded
    by sufficient finite penalties. The supplied exact oracle choose(scores)
    must maximize the additive scores over global minimizers of that
    energy including any unary costs. Arbitrary consistent or varying
    tie resolution is allowed.
    """
    sizes = tuple(sizes)
    if any(type(n) is not int or n < 1 for n in sizes):
        raise ValueError("invalid domain")
    rows, calls, bits = _span(sizes, choose)
    parent = list(range(len(sizes)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def join(i, j):
        a, b = root(i), root(j)
        parent[max(a, b)] = min(a, b)

    def blocks():
        groups = defaultdict(list)
        for i in range(len(parent)):
            groups[root(i)].append(i)
        return tuple(map(tuple, groups.values()))

    columns = defaultdict(dict)
    for p, row in rows.items():
        for c, v in row.items():
            join(p[0], c[0])
            columns[c][p] = v
    affine = blocks()
    mixed = defaultdict(int)
    for i, j, table in pairs:
        if not (type(i) is type(j) is int and 0 <= i < j < len(sizes)
                and len(table) == sizes[i]
                and all(len(r) == sizes[j] and all(type(v) is int for v in r)
                        for r in table)):
            raise ValueError("invalid energy table")
        if root(i) == root(j):
            continue
        for a, row in enumerate(table):
            for b, cost in enumerate(row):
                if cost:
                    for p, u in columns[i, a].items():
                        for q, v in columns[j, b].items():
                            key = (p, q) if p < q else (q, p)
                            mixed[key] += cost*u*v
    for (p, q), v in mixed.items():
        if v:
            join(p[0], q[0])
    return Teams(blocks(), affine, len(rows), calls, bits)
