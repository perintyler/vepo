"""Three-batch zero-error inspection of an ordered chain of paired sites."""

from dataclasses import dataclass
from fractions import Fraction
from math import exp, expm1, log1p

from reuse_waves import Result


@dataclass(frozen=True)
class Menu:
    size: int
    # For ticket i use row i on A and the reflected row -1-i on B.
    reaches: tuple[tuple[int, int], ...]


@dataclass(frozen=True)
class Price:
    expected_upper: Fraction
    hard_limit: int


def propose(size, *, tickets=256):
    """Discretize the reflected distribution. Only price() certifies costs."""
    if type(size) is not int or size <= 0:
        raise ValueError("positive size required")
    if type(tickets) is not int or tickets < 2 or tickets % 2:
        raise ValueError("positive even ticket count required")
    lower = [-log1p(-(i + 0.5) / tickets) for i in range(tickets // 2)]
    tail = lower + [2 - x for x in reversed(lower)]
    a = sum(exp(i / tickets) * expm1(1 / tickets) * x
            for i, x in enumerate(tail))
    scale = size / (2*a + 3)
    half_step = -expm1(-0.5 / tickets)
    first = 0.0
    rows = []
    for y in tail:
        second = a + y
        first += half_step * (second - first)
        rows.append((int(first * scale), int(second * scale)))
        first += half_step * (second - first)
    return Menu(size, tuple(rows))


def price(menu):
    """Bound the mean and worst reads exactly for these integer reaches."""
    if (type(menu) is not Menu or type(menu.size) is not int or menu.size <= 0
            or type(menu.reaches) is not tuple or not menu.reaches):
        raise ValueError("invalid menu")
    rows, n = menu.reaches, menu.size
    if any(type(row) is not tuple or len(row) != 2 or
           any(type(x) is not int or not 0 <= x <= n for x in row)
           for row in rows):
        raise ValueError("invalid reach")
    if max(s for s, _ in rows) > min(t for _, t in rows):
        raise ValueError("first and second reach ranges overlap")

    # Singleton excess at depth x is s-x, t-x, or d. Sum affine
    # pieces, changing intercept at s and removing the slope at t.
    intercept = [0] * (n + 1)
    slope = [0] * (n + 1)
    terminal = worst = 0
    for (s, t), (_, v) in zip(rows, reversed(rows)):
        d = n - t - v
        if d < 0:
            raise ValueError("overlapping inspection fronts")
        terminal += d
        worst = max(worst, s, t-s, d)
        intercept[0] += s
        intercept[s] += t-s
        intercept[t] += d-t
        slope[t] += 1
    a, b, peak = 0, -len(rows), 0
    for x in range(n + 1):
        a += intercept[x]
        b += slope[x]
        peak = max(peak, a + b*x)
    cap = n + worst
    bound = n + Fraction(2*peak - terminal, len(rows))
    return Price(min(bound, Fraction(cap)), cap)


def inspect(size, menu, ticket, probe, *, budget):
    """Check a fixed tape, using a ticket chosen independently of that tape."""
    costs = price(menu)
    if type(size) is not int or size != menu.size:
        raise ValueError("stale menu")
    if type(ticket) is not int or not 0 <= ticket < len(menu.reaches):
        raise ValueError("invalid ticket")
    if type(budget) is not int or budget < costs.hard_limit:
        raise ValueError("budget below hard limit")

    batches = reads = 0
    zeros = {"A": 0, "B": 0}
    high, low = -1, size

    def buy(a, b):
        nonlocal batches, reads, high, low
        sites = tuple(("A", i) for i in a) + tuple(("B", i) for i in b)
        if not sites:
            return
        batches += 1
        reads += len(sites)
        if batches > 3 or reads > costs.hard_limit:
            raise RuntimeError("inspection limit exceeded")
        bits = probe(sites)
        if (type(bits) is not tuple or len(bits) != len(sites)
                or any(type(x) is not bool for x in bits)):
            raise ValueError("expected a boolean tuple in request order")
        for (side, i), bit in zip(sites, bits):
            if not bit:
                zeros[side] |= 1 << i
            elif side == "A":
                high = max(high, i)
            else:
                low = min(low, i)

    left, right = 0, size
    for top, bottom in zip(menu.reaches[ticket], menu.reaches[-1-ticket]):
        buy(range(size-top, right), range(left, bottom))
        left, right = bottom, size-top
        if high >= low:
            break
        if high >= 0:
            buy((), range(left, high+1))
            break
        if low < size:
            buy(range(low, right), ())
            break
    else:
        buy(range(left, right), range(left, right))

    witness = (high, low) if high >= low else None
    if witness is None:
        # Every potentially changed A needs its entire B prefix unchanged.
        last = ((1 << size) - 1 - zeros["A"]).bit_length()
        prefix = (1 << last) - 1
        if zeros["B"] & prefix != prefix:
            raise RuntimeError("incomplete equality cover")
    return Result(batches, reads, witness, zeros["A"], zeros["B"])
