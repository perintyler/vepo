"""Index distinct visible repairs with minimum physical distance."""

from attached_rules import TRUE
from migration_check import require
from nearest_budget import restrict_optima
from nearest_reduce import graded_order, reduce_formula
from order_blocks import Work
from ordinal_diagram import Diagram, ONE, ZERO, scale
from repair_rules import labels, toggle, valid


class IndexWork(Work):
    def charge(self, key, n, limit=40000000):
        if key == "nodes":
            limit = 160000
        super().charge(key, n, limit)


class Memo(dict):
    def __setitem__(self, key, value):
        if len(self) >= 260000:
            raise OverflowError("nearest memo")
        super().__setitem__(key, value)


def compile_buckets(rows, seq, visible, work):
    pos = {i: j for j, i in enumerate(seq)}
    dd = Diagram(work)
    dd.memo = Memo()

    def neg(z):
        return dd.apply(False, ONE, scale(-1, z))

    def forget(left, right):
        # Both are Boolean until the hidden phase is complete.
        if left == ONE or right == ONE:
            return ONE
        if left == ZERO or left == right:
            return right
        if right == ZERO:
            return left
        return neg(dd.apply(True, neg(left), neg(right)))

    def product(factors):
        layer = sorted(factors)
        while len(layer) > 1:
            layer = [dd.apply(True, layer[j], layer[j+1]) if j+1 < len(layer) else layer[j]
                     for j in range(0, len(layer), 2)]
        return layer[0] if layer else ONE

    pool = [[] for _ in seq]
    for c in sorted(map(sorted, rows)):
        require(c)
        z = ZERO
        for x in sorted(c, key=lambda i: -pos[abs(i)]):
            k = pos[abs(x)]
            z = dd.mk(k, z, ONE) if x > 0 else dd.mk(k, ONE, z)
        pool[k].append(z)
    value = 1
    trace = []
    for k, i in enumerate(seq):
        work["step"] = k
        if i in visible and "projected" not in work:
            work["projected"] = work["nodes"]
        left, right = [product([dd.branch(z, k, side) for z in pool[k]]) for side in (0, 1)]
        trace.append((i, left, right))
        result = dd.apply(False, left, right) if i in visible else forget(left, right)
        require(result != ZERO)
        if result[1]:
            j = dd.nodes[result[1]][0]
            require(j > k)
            pool[j].append(result)
        else:
            require(i in visible or result == ONE)
            value *= result[0]
            if value.bit_length() > 8192:
                raise OverflowError("nearest count")
    work["memo"] = len(dd.memo)
    return value, trace, dd.nodes


class EndpointIndex:
    """Shared physical model and inverse checks for the two source indexes."""

    def __init__(self, model, base, final, callers, chunks):
        self.model = model.copy()
        self.base = tuple(map(tuple, base))
        self.final = tuple(map(tuple, final))
        self.callers = {j: tuple(q) for j, q in callers.items()}
        self.obs = {j: tuple(q) for j, (_, q, _) in enumerate(chunks)}
        self.work = IndexWork()
        self.active = labels(self.model, self.obs)

    def _evaluate(self, edge, bits, work):
        count, j = edge
        while j:
            work.charge("lookups", 1)
            level, low, high = self.nodes[j]
            factor, j = high if bits[self.seq[level]] else low
            count *= factor
        return count

    def _recover(self, bits, distance, changes, work):
        selected = {i for i in self.fixed if i > 0}
        selected.update(i for i, t in self.expand.items() if bits[abs(t)] == (t > 0))
        work.charge("audit", sum(map(len, self.rows)))
        require(all(any((abs(t) in selected) == (t > 0) for t in c) for c in self.rows))
        n = max(self.model, default=0)
        old = toggle(self.model, {i for i in self.model if i in selected})
        new = toggle(self.model, {i for i in self.model if i+n in selected})
        require(all((i+2*n in selected) == (old[i] != new[i]) for i in old))
        require(valid(old, self.base) and valid(new, self.final))
        require(labels(old, self.callers) == labels(new, self.callers))
        require(labels(old, self.obs) == self.active)
        require(sum(old[i] != new[i] for i in old) == distance)
        visible = {i-TRUE-1 for i in selected if i > TRUE}
        require(labels(new, self.obs) == visible)
        delta = frozenset(self.active ^ visible)
        require(changes is None or changes == delta)
        return delta, old, new


class Nearest(EndpointIndex):
    """Each rank represents one activity vector, independent of its physical aliases."""

    def __init__(self, model, base, final, callers, chunks):
        super().__init__(model, base, final, callers, chunks)
        self.count = 0
        self.distance = None
        try:
            self._build()
        except RecursionError as exc:
            raise OverflowError("nearest depth") from exc

    def _build(self):
        result = restrict_optima(self.model, self.base, self.final, self.callers, self.obs, self.work)
        if result is None:
            return
        self.distance, self.rows, flags = result
        rows, visible, self.fixed, self.expand = reduce_formula(self.rows, flags, self.work)
        self.seq = graded_order(rows, visible, self.expand, self.work)
        self.count, self.trace, self.nodes = compile_buckets(rows, self.seq, visible, self.work)
        self.inverse = {abs(t): (i-TRUE-1, t < 0) for i, t in self.expand.items() if i > TRUE}
        require(self.inverse.keys() == visible)

    def select(self, rank, work, prefer_true=False):
        """Return changed occurrence IDs, an old representative and a final model."""
        require(type(rank) is int and 0 <= rank < self.count)
        return self._walk(work, rank, None, prefer_true)[1:]

    def rank(self, changes, work):
        """Reject inconsistent, infeasible and non-minimizing visible changes."""
        items = tuple(changes)
        require(self.count and all(type(i) is int and i in self.obs for i in items))
        return self._walk(work, None, frozenset(items), False)[0]

    def _walk(self, work, rank, changes, prefer_true):
        target = self.active ^ changes if changes is not None else None
        bits = {}

        start, mass = 0, self.count
        for i, low, high in reversed(self.trace):
            work.charge("steps", 1)
            left, right = self._evaluate(low, bits, work), self._evaluate(high, bits, work)
            if i in self.inverse:
                # Factors outside the bucket multiply both blocks by the same integer.
                require(left+right > 0 and mass % (left+right) == 0)
                size = mass // (left+right) * left
                if target is None:
                    take = rank >= start+size
                else:
                    j, negative = self.inverse[i]
                    take = (j in target) ^ negative
                if take:
                    start += size
                mass = mass-size if take else size
                require(mass > 0)
            else:
                require((left or right) and left in (0, 1) and right in (0, 1))
                take = bool(right and (prefer_true or not left))
            bits[i] = take

        require(mass == 1 and (rank is None or start == rank))
        return start, *self._recover(bits, self.distance, changes, work)
