"""Exact adaptive inspection with one missing leave-one-out table. See INSURANCE.md."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from functools import cache


@dataclass(frozen=True)
class Query:
    index: int
    off: Query | None
    on: Query | None


@dataclass(frozen=True)
class Choice:
    probability: Fraction
    tree: Query
    risks: tuple[Fraction, Fraction]


@dataclass(frozen=True)
class Plan:
    choices: tuple[Choice, ...]
    regret: Fraction
    optima: tuple[Fraction, Fraction]
    dual_weight: Fraction


def _laws(tables):
    """Recover the two extreme aggregate parity shifts by edge sums."""
    if type(tables) is not tuple or not 2 <= len(tables) <= 8:
        raise ValueError("expected a tuple of 2..8 tables")
    size = 1 << len(tables)
    missing = [1 << j for j, t in enumerate(tables) if t is None]
    if len(missing) != 1:
        raise ValueError("expected one missing table")
    bit, = missing
    total = None
    for t in tables:
        if t is None:
            continue
        if (type(t) is not tuple or len(t) != size // 2
                or any(type(v) is not int or not 0 <= v < 2**63 for v in t)):
            raise ValueError("expected one unsigned 63-bit count per assignment")
        if total is None:
            total = sum(t)
        if not total or sum(t) != total:
            raise ValueError("expected equal positive totals")

    def pair(x, b):
        # Delete bit b from the row index, packing higher indices down.
        return tables[b.bit_length() - 1][(x & (b - 1)) | ((x >> 1) & -b)]

    base = [0] * size
    sign = [1 - 2 * ((x & ~bit).bit_count() % 2) for x in range(size)]
    for x in range(size):
        rest = x & ~bit
        if rest:
            b = rest & -rest
            base[x] = pair(x, b) - base[x ^ b]
        while rest:
            b = rest & -rest
            if base[x] + base[x ^ b] != pair(x, b):
                raise ValueError("inconsistent edge sums")
            rest ^= b

    low, high = base.copy(), base.copy()
    for anchor in (0, bit):
        rows = [x for x in range(size) if x & bit == anchor]
        left = -min(base[x] for x in rows if sign[x] == 1)
        right = min(base[x] for x in rows if sign[x] == -1)
        if left > right:
            raise ValueError("no nonnegative joint law")
        for x in rows:
            low[x] += sign[x] * left
            high[x] += sign[x] * right
    return low, high, total


@dataclass(frozen=True)
class _Line:
    start: int
    slope: int
    tree: Query | None


def _envelope(lines):
    """Keep one witness for each open piece, ordered by increasing parameter."""
    hull = []
    for line in sorted(lines, key=lambda p: (-p.slope, p.start)):
        if hull and line.slope == hull[-1][1].slope:
            continue
        while hull:
            t, last = hull[-1]
            cross = Fraction(line.start - last.start, last.slope - line.slope)
            if cross > t:
                break
            hull.pop()
        begin = cross if hull else Fraction(0)
        if begin < 1:
            hull.append((begin, line))
    return hull


def _combine(index, off, on):
    # A child changes its optimal policy only at a breakpoint of its own.
    i = j = 0
    while True:
        a, b = off[i][1], on[j][1]
        yield _Line(a.start + b.start, a.slope + b.slope,
                    Query(index, a.tree, b.tree))
        x = off[i + 1][0] if i + 1 < len(off) else 1
        y = on[j + 1][0] if j + 1 < len(on) else 1
        if x == y == 1:
            return
        if x <= y:
            i += 1
        if y <= x:
            j += 1


def plan(edges, tables):
    """Minimize worst excess ambiguity with n−1 distinct inspections per row."""
    low, high, total = _laws(tables)
    size = len(low)
    if (type(edges) is not tuple or len(edges) > 256
            or any(type(e) is not int or not 0 <= e < size for e in edges)):
        raise ValueError("expected at most 256 conflict masks of the stated width")
    conflict = [any(x & e == e for e in edges) for x in range(size)]

    @cache
    def solve(free, active):
        if free.bit_count() == 1:
            other = active | free
            a = b = 0
            if conflict[active] != conflict[other]:
                a = low[active] + low[other]
                b = high[active] + high[other]
            return [(Fraction(0), _Line(a, b - a, None))]
        lines = []
        bits = free
        while bits:
            bit = bits & -bits
            bits ^= bit
            off = solve(free ^ bit, active)
            on = solve(free ^ bit, active | bit)
            lines.extend(_combine(bit.bit_length() - 1, off, on))
        return _envelope(lines)

    hull = solve(size - 1, 0)
    solve.cache_clear()
    a = hull[0][1].start
    last = hull[-1][1]
    b = last.start + last.slope
    chord = b - a

    def choice(line, weight):
        return Choice(weight, line.tree, (Fraction(line.start, total),
                                          Fraction(line.start + line.slope, total)))

    # Maximize the envelope minus its chord. At the peak mix to slope zero.
    for i, (t, line) in enumerate(hull):
        if line.slope == chord:
            choices = (choice(line, Fraction(1)),)
            break
        if line.slope < chord:
            prev = hull[i - 1][1]
            p = Fraction(chord - line.slope, prev.slope - line.slope)
            choices = (choice(prev, p), choice(line, 1 - p))
            break
    optima = Fraction(a, total), Fraction(b, total)
    regret = sum(c.probability * c.risks[0] for c in choices) - optima[0]
    return Plan(choices, regret, optima, t)
