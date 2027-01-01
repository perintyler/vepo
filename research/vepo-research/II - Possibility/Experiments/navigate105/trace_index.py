"""Index and route optimal dictionaries without materializing the anchors."""

from collections import Counter
from functools import cache

from dictionary_proof import B_NAMES, CONTROLS, F, FIXED, M, ONES, certify
from guarded_reach import Diagram, clamp, digit
from products import bits


def value(d, u, x):
    while u > 1:
        i, lo, hi = d.nodes[u]
        u = hi if x & digit(i) else lo
    return u


def revealed(d, terms, x):
    return sum(value(d, v, x) << j for j, v in enumerate(terms))


class LabelIndex:
    """Lexicographic order of zero-filled trace labels, file 1 first."""

    def __init__(self, d, terms, guard=1):
        for i in range(d.n, 0, -1):
            node = terms[i-1]
            if node != 1:
                guard = d.apply(guard, d.apply(node, d.literal(-i), True))
        self.d = d
        self.root = guard
        self.counts = {0: 0, 1: 1}
        self.size = self._count(guard, 1)

    def _count(self, u, i):
        j, lo, hi = self.d.nodes[u]
        if u not in self.counts:
            self.counts[u] = self._count(lo, j+1) + self._count(hi, j+1)
        return self.counts[u] << (j-i)

    def _branches(self, u, i):
        j, lo, hi = self.d.nodes[u]
        return (lo, hi) if j == i else (u, u)

    def rank(self, x):
        if not 0 <= x < 1 << self.d.n:
            raise ValueError("input outside the file product")
        u, k = self.root, 0
        for i in range(1, self.d.n+1):
            lo, hi = self._branches(u, i)
            if x & digit(i):
                k += self._count(lo, i+1)
                u = hi
            else:
                u = lo
        if not u:
            raise ValueError("not a canonical label")
        return k

    def read(self, k):
        if not 0 <= k < self.size:
            raise IndexError("address outside the label index")
        u, x = self.root, 0
        for i in range(1, self.d.n+1):
            lo, hi = self._branches(u, i)
            count = self._count(lo, i+1)
            if k < count:
                u = lo
            else:
                u = hi
                k -= count
                x |= digit(i)
        assert u == 1 and not k
        return x


def eliminate(forms, requested, spare):
    """Store pivot rows and the XOR of requested equations forming each row."""
    pivots = {}
    for b in bits(requested):
        row, rhs = forms[b] & spare, b
        while row:
            first = row & -row
            if first not in pivots:
                pivots[first] = row, rhs
                break
            u, v = pivots[first]
            row ^= u
            rhs ^= v
        else:
            raise ValueError("dependent equations")
    return tuple((k, *pivots[k]) for k in sorted(pivots, reverse=True))


def correction(steps, need):
    delta = 0
    for pivot, row, rhs in steps:
        if ((row & delta).bit_count() + (rhs & need).bit_count()) % 2:
            delta |= pivot
    return delta


class Router:
    def __init__(self, n, ids, graph, masks, forms, special):
        if not __debug__:
            raise RuntimeError("verification requires assertions")
        self.d = d = Diagram(n)
        self.forms = dict(forms)
        self.ids = dict(ids)
        self.plans = {}
        self.stats = Counter()
        self.cells = None
        self.steps = cache(lambda e, f: eliminate(self.forms, e, f))
        main, extra = certify(d, ids, graph, masks, forms, special, self.stats, router=self)
        self.primary = LabelIndex(d, self.primary_reads)
        assert self.primary.size == main
        if special:
            h = clamp(d, graph, FIXED | digit(133), ONES | digit(133))
            a, _ = d.reveals(ids[b"main"], h, masks)
            b, _ = d.reveals(ids[B_NAMES[0]], h, masks)
            self.base_a = [0 if digit(i) & (M | F) else v for i, v in enumerate(a, 1)]
            self.base_b = b
            equal = d.cube(FIXED, ONES)
            for i, (u, v) in enumerate(zip(a, b), 1):
                if not digit(i) & (M | F) and u != v:
                    assert u == 1
                    equal = d.apply(equal, v)
            self.cells = LabelIndex(d, self.base_a, equal)
            assert self.cells.size * 2 == extra
        self.size = main + extra

    def register(self, i, k, e, spare, normalize):
        if len(self.plans) >= 1_000_000:
            raise OverflowError("routing table budget")
        self.plans[i, k] = normalize, self.steps(e, spare)

    def fill(self, x, seen):
        y = sum(b for b, row in self.forms.items() if (x & row).bit_count() % 2)
        if self.cells:
            first = bool(x & digit(60) & seen)
            second = bool(x & digit(84)) and not x & digit(15)
            if first != second:
                y ^= digit(104)
        return y

    def anchor(self, k):
        if not 0 <= k < self.size:
            raise IndexError("address outside the dictionary")
        if k < self.primary.size:
            x = self.primary.read(k)
            seen = revealed(self.d, self.primary_reads, x)
            return x | (self.fill(x, seen) & ~seen)
        j, u = divmod(k-self.primary.size, 2)
        x = self.cells.read(j)
        parity = (self.fill(x, revealed(self.d, self.base_a, x)) & M).bit_count() % 2
        return x | digit(133) | (u * digit(104)) | ((parity ^ u) * digit(121))

    def _primary(self, x):
        return self.primary.rank(x & revealed(self.d, self.primary_reads, x))

    def _extra(self, x):
        label = x & revealed(self.d, self.base_a, x)
        return self.primary.size + 2*self.cells.rank(label) + int(bool(x & digit(104)))

    def address(self, x):
        """Inverse on dictionary members only. Use route for arbitrary sources."""
        if not 0 <= x < 1 << self.d.n:
            raise ValueError("input outside the file product")
        j = self._primary(x)
        if self.anchor(j) == x:
            return j
        if self.cells:
            j = self._extra(x)
            if self.anchor(j) == x:
                return j
        raise ValueError("input is not a dictionary member")

    def _corrected(self, x, steps):
        need = x ^ self.fill(x, revealed(self.d, self.primary_reads, x))
        return self._primary(x ^ correction(steps, need))

    def route(self, name, x):
        """Return a matching address for the given root spelling (bytes)."""
        if not 0 <= x < 1 << self.d.n:
            raise ValueError("input outside the file product")
        i = self.ids[name]
        for attempt in range(2):
            k = (sum(1 << j for j, t in enumerate(CONTROLS) if x & digit(t))
                 if self.cells else 0)
            plan = self.plans.get((i, k), ())
            if plan == ():
                return self._primary(x)
            if plan is not None:
                normalize, steps = plan
                return self._corrected(x | digit(79) if normalize else x, steps)

            missing = sum(b for b, v in self.exceptions[i].items() if value(self.d, v, x))
            assert not missing & ~M
            if missing != M:
                return self._corrected(x, self.steps(missing, F))
            need = x ^ self.fill(x, revealed(self.d, self.primary_reads, x))
            if not (need & M).bit_count() % 2:
                return self._corrected(x, self.steps(M ^ digit(121), F))
            assert not attempt and x & FIXED == ONES and x & digit(133)
            diff = revealed(self.d, self.base_a, x) & ~revealed(self.d, self.base_b, x)
            if not diff:
                return self._extra(x)
            x ^= diff & -diff
        raise AssertionError("at most one parity flip")
