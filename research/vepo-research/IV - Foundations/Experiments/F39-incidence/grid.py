"""Fixed-width recovery menus built from affine hyperplanes. See GRID.md."""
from dataclasses import dataclass
from fractions import Fraction
from math import gcd, lcm


def _digits(task, m, k):
    for _ in range(k):
        task, digit = divmod(task, m)
        yield digit


def _normal(points):
    # Find an integer normal before reducing modulo m. A modular pivot
    # need not be invertible, even when the resulting map is surjective.
    base, *others = points
    k = len(base)
    rows = [[Fraction(x - y) for x, y in zip(p, base)] for p in others]
    pivots = []
    for col in range(k):
        i = len(pivots)
        j = next((j for j in range(i, len(rows)) if rows[j][col]), None)
        if j is None:
            continue
        rows[i], rows[j] = rows[j], rows[i]
        rows[i] = [x / rows[i][col] for x in rows[i]]
        for j, row in enumerate(rows):
            if j != i and row[col]:
                rows[j] = [x - row[col] * y for x, y in zip(row, rows[i])]
        pivots.append(col)
    free = next(j for j in range(k) if j not in pivots)
    vector = [Fraction(0)] * k
    vector[free] = Fraction(1)
    for col, row in zip(pivots, rows):
        vector[col] = -row[free]
    scale = lcm(*(x.denominator for x in vector))
    integral = [int(x * scale) for x in vector]
    divisor = gcd(*integral)
    return tuple(x // divisor for x in integral)


@dataclass(frozen=True)
class Pool:
    tasks: int
    modulus: int
    normal: tuple
    offset: int

    @property
    def bound(self):
        """Upper bound on eligible tasks, including a partial final grid."""
        if not self.normal:
            return self.tasks
        block = self.modulus ** len(self.normal)
        full, tail = divmod(self.tasks, block)
        group = block // self.modulus
        return full * group + min(tail, group)

    def __contains__(self, task):
        if type(task) is not int or not 0 <= task < self.tasks:
            return False
        digits = _digits(task, self.modulus, len(self.normal))
        return sum(x * y for x, y in zip(self.normal, digits)) % self.modulus == self.offset

    def __iter__(self):
        return (i for i in range(self.tasks) if i in self)

    def sample(self, randrange):
        """Uniform rejection sampling on a decoded pool using a fresh random source."""
        while True:
            task = randrange(self.tasks)
            if task in self:
                return task


class GridDispatch:
    """Public task order and bit budget shared by sender and workers."""

    def __init__(self, tasks, bits):
        if type(tasks) is not int or type(bits) is not int or min(tasks, bits) < 1:
            raise ValueError("positive integer task count and width required")
        self.tasks = tasks
        self.bits = bits
        self.stride = (2**bits - 1) // bits

    def _modulus(self, k):
        # Require at least one complete grid so no decoded pool is empty.
        low, high = 1, self.bits**2 + 1
        while low + 1 < high:
            mid = (low + high) // 2
            size = mid**k
            if size <= self.tasks and size * mid <= self.stride:
                low = mid
            else:
                high = mid
        return low

    def encode(self, pending):
        seen = set()
        for task in pending:
            if type(task) is not int or not 0 <= task < self.tasks:
                raise ValueError("invalid task index")
            if len(seen) <= self.bits:
                seen.add(task)
        k = len(seen)
        if not 1 <= k <= self.bits or (m := self._modulus(k)) == 1:
            return "0" * self.bits
        points = [tuple(_digits(i, m, k)) for i in sorted(seen)]
        normal = _normal(points)
        code = sum(x * y for x, y in zip(normal, points[0])) % m
        for x in reversed(normal):
            code = code * m + x % m
        rank = 1 + (k - 1) * self.stride + code
        return format(rank, f"0{self.bits}b")

    def decode(self, word):
        if (not isinstance(word, str) or len(word) != self.bits
                or not set(word) <= {"0", "1"}):
            raise ValueError("expected a fixed-width binary string")
        rank = int(word, 2)
        if rank == 0:
            return Pool(self.tasks, 1, (), 0)
        layer, code = divmod(rank - 1, self.stride)
        k = layer + 1
        if k > self.bits or (m := self._modulus(k)) == 1 or code >= m**(k + 1):
            raise ValueError("unused code point")
        normal = tuple(_digits(code, m, k))
        if gcd(m, *normal) != 1:
            raise ValueError("nonprimitive normal")
        return Pool(self.tasks, m, normal, code // m**k)
