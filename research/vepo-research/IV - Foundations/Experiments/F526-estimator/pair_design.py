"""Offline design for estimating the squared sign mean using two inspections."""

from dataclasses import dataclass
from fractions import Fraction as F
from math import comb, isqrt, lcm
from secrets import randbelow


def _positive(n):
    return type(n) is int and n > 0


def _corners(d):
    # Degree h polarizations at j high symbols and d-j low symbols.
    return tuple(tuple(
        F(sum(comb(j, k)*comb(d-j, h-k)*3**k*(-1)**(h-k)
              for k in range(h+1)), 7**h*comb(d, h))
        for h in range(d+1)) for j in range(d+1))


def _dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def _rank(draw, size):
    i = draw(size)
    if type(i) is not int or not 0 <= i < size:
        raise ValueError("ticket out of range")
    return i


@dataclass(frozen=True, slots=True)
class Design:
    tasks: int
    coefficients: tuple[F, ...]
    dual: tuple[F, ...]

    def bounds(self) -> tuple[F, F]:
        """Check a certificate. Bounds bracket the best design objective."""
        a, u = self.coefficients, self.dual
        if (not _positive(self.tasks) or type(a) is not tuple or type(u) is not tuple
                or len(a) < 2 or len(a) != len(u)
                or any(type(x) is not F for x in a + u)
                or sum(a) != 1 or sum(map(abs, u)) > 1):
            raise ValueError("invalid design")
        rows = _corners(len(a)-1)
        low = sum(u)
        eta = F(1, isqrt(self.tasks))
        if any(abs(low - _dot(col, u)) > eta for col in zip(*rows)):
            raise ValueError("infeasible dual")
        high = max(abs(_dot(row, a)) for row in rows) + eta*sum(map(abs, a[1:]))
        return low, high

    def sample(self, inspect, *, draw=randbelow) -> F:
        """Request at most two ordered grid positions on a single fresh task."""
        self.bounds()
        a = self.coefficients
        d = len(a)-1
        den = lcm(*(x.denominator for x in a[1:]))
        weights = [int(den*abs(x)) for x in a[1:]]
        total = sum(weights)
        if not total:
            return a[0]
        ticket = _rank(draw, total)
        for h, w in enumerate(weights, 1):
            if ticket < w:
                break
            ticket -= w

        left = _rank(draw, 8**d)
        right = left
        remaining = h
        for j in range(d):
            if _rank(draw, d-j) < remaining:
                shift = 3*j
                old = (left >> shift) & 7
                new = (old + 1 + _rank(draw, 7)) % 8
                right += (new - old) << shift
                remaining -= 1
        answers = inspect((left, right))
        if (type(answers) is not tuple or len(answers) != 2
                or any(type(x) is not bool for x in answers)):
            raise ValueError("expected a pair of Boolean labels")
        positive = (answers[0] == answers[1]) == (a[h] > 0)
        return a[0] + F(total if positive else -total, den)


def optimize(axes: int, tasks: int, *, pivots: int = 160) -> Design:
    """Rational simplex with an explicit cap. Check bounds for the residual gap."""
    if not _positive(axes) or not _positive(tasks) or type(pivots) is not int or pivots < 0:
        raise ValueError("positive axes and tasks, nonnegative pivot cap required")
    d = axes
    k = _corners(d)
    eta = F(1, isqrt(tasks))
    # Maximize sum(a) inside the unit ball of the objective. Split a into
    # positive and negative parts. Each signed corner adds one inequality.
    rows = []
    for sign in (1, -1):
        for row in k:
            rows.append([part*sign*x + (eta if h else 0)
                         for part in (1, -1) for h, x in enumerate(row)] + [F(1)])
    m = len(rows)
    rows.append([F(-1)]*(d+1) + [F(1)]*(d+1) + [F(0)])
    basic = list(range(m, 2*m))
    free = list(range(m))
    for _ in range(pivots):
        j = min(range(m), key=lambda j: (rows[-1][j], free[j]))
        if rows[-1][j] >= 0:
            break
        i = min((i for i in range(m) if rows[i][j] > 0),
                key=lambda i: (rows[i][-1]/rows[i][j], basic[i]))
        pivot = rows[i][j]
        new = [t/pivot for t in rows[i]]
        new[j] = 1/pivot
        for t, row in enumerate(rows):
            if t != i and row[j]:
                factor = row[j]
                rows[t] = [x - factor*y for x, y in zip(row, new)]
                rows[t][j] = -factor*new[j]
        rows[i] = new
        basic[i], free[j] = free[j], basic[i]

    value = rows[-1][-1]
    if value:
        x = [F(0)]*(2*m)
        for i, var in enumerate(basic):
            x[var] = rows[i][-1]
        a = tuple((x[h]-x[h+d+1])/value for h in range(d+1))
    else:
        a = (F(1),) + (F(0),)*d

    # Independent interpolation bound remains valid at any early stop.
    u = tuple(F(comb(d, j)*2**j*(-1)**(d-j), 3**d) for j in range(d+1))
    if min(rows[-1][:-1]) >= 0:
        prices = dict(zip(free, rows[-1]))
        u = tuple((prices.get(m+j, F(0)) - prices.get(m+j+d+1, F(0)))/value
                  for j in range(d+1))
    plan = Design(tasks, a, u)
    plan.bounds()
    return plan
