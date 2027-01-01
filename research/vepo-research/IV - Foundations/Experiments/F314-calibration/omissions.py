"""Calibrate nested omission sets against complete iid rows. See OMISSIONS.md."""

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class Omission:
    order_index: int
    lengths: tuple[int, ...]
    omitted: int
    required: int
    ambiguous_rows: int
    cutoff: int


def _full(width):
    if type(width) is not int or not 1 <= width <= 4096:
        raise ValueError("expected width in 1..4096")
    return (1 << width) - 1


def _mask(x, full):
    if type(x) is not int or not 0 <= x <= full:
        raise ValueError("expected bit mask of the stated width")


def _order(order, width):
    if (type(order) is not tuple or len(order) > width
            or any(type(i) is not int or not 0 <= i < width for i in order)
            or len(set(order)) != len(order)):
        raise ValueError("expected distinct input indices")


def _edges(edges, full):
    if type(edges) is not tuple or len(edges) > 16384:
        raise ValueError("expected a tuple of at most 16384 edge masks")
    for edge in edges:
        _mask(edge, full)


def pilot_order(width, active, permutation):
    """Restrict a supplied full permutation to active bits in a pilot row."""
    _mask(active, _full(width))
    _order(permutation, width)
    if len(permutation) != width:
        raise ValueError("expected a full permutation")
    return tuple(i for i in permutation if active >> i & 1)


def resolve(width, edges, omitted, active):
    """True for a forced conflict, False for forced absence, None if undecided."""
    full = _full(width)
    _edges(edges, full)
    _mask(omitted, full)
    _mask(active, full)
    if active & omitted:
        raise ValueError("supply outcomes of observed inputs only")
    if any(active & e == e for e in edges):
        return True
    possible = active | omitted
    if any(possible & e == e for e in edges):
        return None
    return False


def _cutoff(h, risk, tail):
    # Exact binomial lower tail with common denominator b**h.
    a, b = risk.numerator, risk.denominator
    bound = tail.numerator * b**h // tail.denominator
    mass = (b - a)**h
    total = 0
    for i in range(h + 1):
        total += mass
        if total > bound:
            return i - 1
        mass = mass * (h - i) * a // ((i + 1) * (b - a))
    raise AssertionError("tail must be less than one")


def _vertices(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask -= bit


def _onset(row, ranks, terms, never):
    # Once a prefix is ambiguous, every longer one is too.
    last_witness = 0
    first_possible = never
    for term in terms:
        first = never
        missing = 0
        for i in term:
            first = min(first, ranks[i])
            if not row >> i & 1:
                missing = max(missing, ranks[i])
        if missing:
            first_possible = min(first_possible, missing)
        else:
            last_witness = max(last_witness, first)
    return last_witness or first_possible


def calibrate(width, edges, orders, validation, *, risk, delta=Fraction(1, 20)):
    """Select the longest certified prefix. Fix orders before validation."""
    full = _full(width)
    _edges(edges, full)
    if type(orders) is not tuple or not 1 <= len(orders) <= 64:
        raise ValueError("expected 1..64 orders")
    for order in orders:
        _order(order, width)
    if type(validation) is not tuple or not 1 <= len(validation) <= 4096:
        raise ValueError("expected 1..4096 complete validation rows")
    for row in validation:
        _mask(row, full)
    for q in (risk, delta):
        if type(q) is not Fraction or not 0 < q < 1 or q.denominator > 65535:
            raise ValueError("expected proper Fraction with denominator <= 65535")

    h = len(validation)
    cutoff = _cutoff(h, risk, delta / len(orders))
    constant = not edges or 0 in edges
    terms = ()
    if not constant and cutoff >= 0:
        if h * len(orders) * sum(e.bit_count() for e in edges) > 4000000:
            raise ValueError("incidence limit exceeded")
        terms = tuple(tuple(_vertices(e)) for e in edges)

    lengths = []
    counts = []
    for order in orders:
        chosen = len(order) if constant else 0
        count = 0
        if terms:
            never = len(order) + 1
            ranks = [never] * width
            for j, i in enumerate(order, 1):
                ranks[i] = j
            histogram = [0] * (never + 1)
            for row in validation:
                histogram[_onset(row, ranks, terms, never)] += 1
            for j in range(1, never):
                if count + histogram[j] > cutoff:
                    break
                count += histogram[j]
                chosen = j
        lengths.append(chosen)
        counts.append(count)
    index = max(range(len(orders)), key=lengths.__getitem__)
    mask = sum(1 << i for i in orders[index][:lengths[index]])
    return Omission(index, tuple(lengths), mask, full ^ mask, counts[index], cutoff)
