"""Disclose setup triples before binding a saved proposal. See TRIPLE_SETUP.md."""
from dataclasses import dataclass
from fractions import Fraction
from secrets import randbelow

from audit import Result
from portfolio import full_id
from visibility import syntax


@dataclass(frozen=True)
class Setup:
    anchor: str
    included: bool
    cells: tuple[tuple[tuple[str, str, str], ...], ...]
    leftovers: tuple[str, ...]

    def touched(self, opening):
        names = set(opening)
        return tuple(t for cell in self.cells for t in cell if names.intersection(t))


def profiles(h, r):
    """Return (probability, counts) pairs. Counts index triples with 0..3 hits."""
    if type(h) is not int or h < 2 or type(r) is not int or not 0 <= r <= 3 * h:
        raise ValueError("expected h >= 2 and 0 <= r <= 3h")
    # j counts co-located hit pairs, k counts fully occupied triples.
    bottom = {}
    for k in range(max(0, r - 2 * h), r // 3 + 1):
        lo = max(3 * k, r - h + k)
        hi = (r + 3 * k) // 2
        if lo <= hi:
            for j in (lo, hi):
                bottom.setdefault(j, k)
    hull = []
    for j, k in sorted(bottom.items()):
        while len(hull) > 1:
            (a, b), (c, d) = hull[-2:]
            if (d - b) * (j - c) < (k - d) * (c - a):
                break
            hull.pop()
        hull.append((j, k))

    def counts(j, k):
        return h - r + j - k, r - 2 * j + 3 * k, j - 3 * k, k

    q = Fraction(r * (r - 1), 3 * h - 1)
    for i, (j, k) in enumerate(hull):
        if q == j:
            return ((Fraction(1), counts(j, k)),)
        if q < j:
            a, b = hull[i - 1]
            w = (q - a) / (j - a)
            return ((1 - w, counts(a, b)), (w, counts(j, k)))
    raise ArithmeticError("pair moment outside hull")


def _shuffle(values, choose):
    values = list(values)
    for i in range(len(values) - 1, 0, -1):
        j = choose(i + 1)
        values[i], values[j] = values[j], values[i]
    return values


def _sample_cell(cell, r, choose):
    menu = profiles(len(cell), r)
    weight, counts = menu[0]
    if len(menu) > 1 and choose(weight.denominator) >= weight.numerator:
        counts = menu[1][1]
    loads = [j for j, count in enumerate(counts) for _ in range(count)]
    hits = set()
    for triple, load in zip(cell, _shuffle(loads, choose)):
        if load == 3:
            hits.update(triple)
        elif load:
            singled = triple[choose(3)]
            if load == 1:
                hits.add(singled)
            else:
                hits.update(set(triple) - {singled})
    return hits


def run(paths, bind, *, triples=3, inspect=syntax, error=0, draw=randbelow):
    """Return (public setup, immutable revision, result). Default to full coverage."""
    if isinstance(paths, str):
        raise ValueError("expected a sequence of path names")
    paths = tuple(paths)
    n = len(paths)
    if (n < 10 or n % 2 or any(type(p) is not str or not p for p in paths)
            or len(set(paths)) != n):
        raise ValueError("expected an even panel of at least ten distinct names")
    if type(triples) is not int or not 2 <= triples <= (n - 1) // 3:
        raise ValueError("need at least one complete cell of at least two triples")
    if type(error) not in (int, Fraction) or not 0 <= error <= 1:
        raise ValueError("expected an exact error cap between zero and one")
    partial = error >= Fraction(n, 2 * (n - 1))

    def choose(limit):
        j = draw(limit)
        if type(j) is not int or not 0 <= j < limit:
            raise ValueError("invalid draw")
        return j

    included = not partial or choose(2) == 1
    size = 3 * triples
    count = (n - 1) // size
    cells = []
    for i in range(count):
        names = paths[1 + i * size:1 + (i + 1) * size]
        if partial:
            names = _shuffle(names, choose)
        cells.append(tuple(tuple(names[j:j + 3]) for j in range(0, size, 3)))
    extra = paths[1 + count * size:]
    setup = Setup(paths[0], included, tuple(cells), extra)
    delta = bind(setup)
    if type(delta) is not str or not full_id(delta):
        raise ValueError("expected full immutable Delta ID")

    # Only after binding, draw the hidden totals from a uniform sample.
    if partial:
        selected = {paths[0]} if included else set()
        sample = set(_shuffle(paths[1:], choose)[:n // 2 - int(included)])
        selected.update(sample.intersection(extra))
        for cell in cells:
            total = sum(p in sample for triple in cell for p in triple)
            selected.update(_sample_cell(cell, total, choose))
        first = tuple(p for p in paths if p in selected)
        rest = tuple(p for p in paths if p not in selected)
    else:
        first, rest = paths, ()

    def check(batch):
        reply = inspect(delta, batch)
        if (type(reply) is not dict or reply.keys() != set(batch)
                or any(type(k) is not str or type(v) is not bool for k, v in reply.items())):
            raise ValueError("expected one Boolean per requested name")
        return {k for k, v in reply.items() if v}

    faults = check(first)
    batches = (first,)
    if rest and len(faults) != 1:
        faults.update(check(rest))
        batches += (rest,)
        rest = ()
    return setup, delta, Result(frozenset(faults), frozenset(rest), batches)
