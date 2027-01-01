"""Address distinct visible outputs by minimum physical distance and ordinal."""

from collections import Counter

from attached_rules import TRUE
from layer_budget import layer_budget
from layer_diagram import compile_layers, low_mass
from migration_check import require
from nearest_index import EndpointIndex
from nearest_reduce import graded_order, reduce_formula


class DistanceLayers(EndpointIndex):
    """The nearest outputs and the outputs first attainable at one extra flip."""

    def __init__(self, model, base, final, callers, chunks):
        super().__init__(model, base, final, callers, chunks)
        self.minimum = None
        self.counts = (0, 0)
        try:
            self._build()
        except RecursionError as exc:
            raise OverflowError("distance layer depth") from exc

    def _build(self):
        result = layer_budget(self.model, self.base, self.final, self.callers, self.obs, self.work)
        if result is None:
            return
        self.minimum, self.rows, flags, tokens = result
        simple, visible, self.fixed, self.expand = reduce_formula(self.rows, flags, self.work)
        require(not tokens.intersection(self.fixed))
        self.seq = graded_order(simple, visible, self.expand, self.work)
        prices = Counter(self.expand[i] for i in tokens if i in self.expand)
        self.counts, self.trace, self.nodes = compile_layers(
            simple, self.seq, visible, prices, self.work)
        self.inverse = {abs(t): (i-TRUE-1, t < 0) for i, t in self.expand.items() if i > TRUE}
        require(self.inverse.keys() == visible)

    def select(self, grade, rank, work, prefer_true=False):
        """Return changed labels and one physical pair at the selected minimum."""
        require(type(grade) is int and grade in (0, 1))
        require(type(rank) is int and 0 <= rank < self.counts[grade])
        return self._walk(grade, rank, None, work, prefer_true)[1:]

    def rank(self, grade, changes, work):
        """Reject inconsistent flags and outputs belonging to a different layer."""
        require(type(grade) is int and grade in (0, 1) and self.counts[grade])
        items = tuple(changes)
        require(all(type(i) is int and i in self.obs for i in items))
        return self._walk(grade, None, frozenset(items), work, False)[0]

    def _walk(self, grade, rank, changes, work, prefer_true):
        target = self.active ^ changes if changes is not None else None
        bits = {}
        start, mass = 0, self.counts
        for i, low, high in reversed(self.trace):
            work.charge("steps", 1)
            left = tuple(self._evaluate(e, bits, work) for e in low)
            right = tuple(self._evaluate(e, bits, work) for e in high)
            if i in self.inverse:
                size = low_mass(mass, left, right, work)
                if target is None:
                    take = rank >= start+size[grade]
                else:
                    j, negative = self.inverse[i]
                    take = (j in target) ^ negative
                if take:
                    start += size[grade]
                    mass = tuple(t-r for t, r in zip(mass, size))
                else:
                    mass = size
                require(min(mass) >= 0 and mass[grade] > 0)
            else:
                # The other factors are independent of this hidden choice.
                fee = 0 if left[0] or right[0] else 1
                require(left[fee] or right[fee])
                take = bool(right[fee] and (prefer_true or not left[fee]))
            bits[i] = take

        require(mass[grade] == sum(mass) == 1 and (rank is None or start == rank))
        return start, *self._recover(bits, self.minimum+grade, changes, work)
