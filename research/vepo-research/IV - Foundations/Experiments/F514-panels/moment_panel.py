"""Offline batched estimation of even sign moments on heterogeneous tasks."""

from dataclasses import dataclass
from fractions import Fraction
from math import comb


def _natural(x):
    return type(x) is int and x >= 1


def _count(size, yes):
    if type(yes) is not int or not 0 <= yes <= size:
        raise ValueError("invalid positive count")


def even_score(size: int, yes: int, order: int = 1) -> Fraction:
    """Average products over all subsets of size twice the order."""
    if not _natural(order) or not _natural(size) or size < 2 * order:
        raise ValueError("insufficient signs for order")
    _count(size, yes)
    # Coefficients of (1+z)^yes (1-z)^(size-yes).
    s = 2 * yes - size
    prev, cur = 1, s
    for i in range(1, 2 * order):
        prev, cur = cur, (s * cur - (size + 1 - i) * prev) // (i + 1)
    return Fraction(cur, comb(size, 2 * order))


def _checks(k, rounds):
    if k == 0:
        return ()
    a = [k]
    while a[-1] > 1 and len(a) < rounds:
        a.append((a[-1] - 1).bit_length())
    return tuple(reversed(a))


@dataclass(frozen=True, slots=True)
class Panel:
    """One task. The design bound is on the target population moment."""

    cap: int
    rounds: int
    bound: Fraction
    order: int = 1
    boundary_squared: int | None = None

    def __post_init__(self):
        if (not all(map(_natural, (self.cap, self.rounds, self.order)))
                or self.cap < 2 * self.order):
            raise ValueError("need positive rounds and cap at least twice the order")
        if type(self.bound) is not Fraction or not 0 < self.bound <= Fraction(1, 4):
            raise ValueError("use an exact bound in (0, 1/4]")
        if self.boundary_squared is not None and not _natural(self.boundary_squared):
            raise ValueError("need a positive integer squared boundary")

    @property
    def _a(self):
        return self.boundary_squared or (9 if self.order == 1 else 16 * self.order)

    def levels(self) -> tuple[tuple[int, int], ...]:
        """Return (scale, integer ticket count) pairs including the terminal scale."""
        r = self.order
        top = 2
        while (2 * top * (r + 2) <= self.cap
               and (2 * top)**r * self.bound <= 1):
            top *= 2
        k = top.bit_length() - 1
        d = _checks(k, self.rounds)[0] * (k if r == 1 else 1)
        # Below a the gate cannot pass even on unanimous replies.
        return tuple((n, (top // n)**r + d * top**(r - 1))
                     for i in range(1, k + 1)
                     if (n := 1 << i) >= self._a or n == top)

    def run(self, draw, buy) -> Fraction:
        """Call draw(total_tickets) once. buy(widths) returns one yes count per block."""
        levels = self.levels()
        total = sum(w for _, w in levels)
        ticket = draw(total)
        if type(ticket) is not int or not 0 <= ticket < total:
            raise ValueError("invalid ticket")
        for n, weight in levels:
            if ticket < weight:
                break
            ticket -= weight
        top = levels[-1][0]
        # Gates consume the same sign stream. Each inspects only its own checkpoints.
        pending = {}
        gates = {}
        for m in (n, n // 2):
            if m == top:
                gates[m] = 1
            elif m == 1 or m < self._a:
                gates[m] = 0
            else:
                js = _checks((top // m).bit_length() - 1, self.rounds)
                pending[m] = [j * m for j in js]

        size = self.order * n
        prefix = {0: 0}
        end = 0
        first = True
        while first or pending:
            # Split at every checkpoint covered, even if another gate requested it.
            limit = max((v[0] for v in pending.values()), default=end)
            cuts = sorted({t for v in pending.values() for t in v if end < t <= limit})
            widths = ([size] if first else []) + [
                t - s for s, t in zip([end] + cuts, cuts)
            ]
            counts = list(buy(tuple(widths)))
            if len(counts) != len(widths):
                raise ValueError("one positive count required per block")
            for w, y in zip(widths, counts):
                _count(w, y)
            if first:
                u = even_score(size, counts.pop(0), self.order)
                first = False
            for t, y in zip(cuts, counts):
                prefix[t] = prefix[end] + 2 * y - (t - end)
                end = t
            for m, v in list(pending.items()):
                while v and v[0] <= end:
                    t = v.pop(0)
                    if m * prefix[t]**2 < self._a * t**2:
                        gates[m] = 0
                        break
                if m in gates or not v:
                    gates.setdefault(m, 1)
                    del pending[m]
        return (gates[n] - gates[n // 2]) * u * Fraction(total, weight)
