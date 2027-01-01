"""Solve all one-unknown inspection games sharing the same known failures."""

from collections import Counter
from functools import cache


def _bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


class Single:
    """Safe pending test locations at given ranks. See SINGLE.md.

    All tests outside the failures and the pending location are passes.
    Cache connected subproblems when ranks are tied. Counts are logical
    operations, including one 'state' per nonempty memo table miss.
    """

    def __init__(self, ranks, footprints, budget, *, factor=True, work=None):
        self.ranks = tuple(ranks)
        if any(type(r) is not int for r in self.ranks):
            raise ValueError('integer ranks required')
        if type(budget) is not int or budget < 0:
            raise ValueError('invalid budget')
        self.work = work if work is not None else Counter()
        self._budget = budget
        self._all = (1 << len(self.ranks)) - 1
        self._factor = factor and len(set(self.ranks)) <= 1
        edges = set()
        for footprint in footprints:
            e = self._mask(footprint)
            if e.bit_count() > budget:
                raise ValueError('oversize footprint')
            if e and e.bit_count() == budget:
                edges.add(e)
        self._edges = tuple(sorted(edges))
        self._incident = [0] * len(self.ranks)
        for e in self._edges:
            for i in _bits(e):
                self._incident[i] |= e
        self._solve = cache(self._compute)

    def _mask(self, indices):
        result = 0
        for i in indices:
            if type(i) is not int or not 0 <= i < len(self.ranks):
                raise IndexError('invalid test')
            result |= 1 << i
        return result

    def _components(self, left):
        while left:
            group = frontier = left & -left
            left ^= frontier
            while frontier:
                bit = frontier & -frontier
                frontier ^= bit
                reach = self._incident[bit.bit_length() - 1]
                adjacent = 0
                for i in _bits(reach):
                    adjacent |= self._incident[i]
                new = adjacent & left
                left ^= new
                group |= new
                frontier |= new
            yield group

    def _locations(self, f):
        if not self._factor:
            return self._solve(f) if f else 0
        out = 0
        for group in self._components(f):
            self.work['components'] += 1
            out |= self._solve(group)
        return out & ~f

    def _compute(self, f):
        self.work['states'] += 1
        threshold = min(self.ranks[i] for i in _bits(f))
        valid = self._all & ~f
        if not self._factor:
            valid &= self._mask(i for i, r in enumerate(self.ranks) if r >= threshold)
        for e in self._edges:
            if e & f:
                self.work['moves'] += 1
                child = self._locations(f & ~e)
                if not e & child:
                    valid &= e | child
                if not valid:
                    break
        return valid

    def locations(self, failed):
        """All indices which can be left individually pending forever safely."""
        return frozenset(_bits(self._locations(self._mask(failed))))

    def leave(self, failed, pending, invalidated):
        """Return a pending index after a move, or None for full inspection.

        Supply a safe singleton state and a declared set. Query every
        unresolved test except the returned index. Recompute failures
        from surviving and newly discovered failures for the next call.
        """
        f = self._mask(failed)
        x = self._mask([pending])
        e = self._mask(invalidated)
        if not (x & self._locations(f)):
            raise ValueError('unsafe starting state')
        if e.bit_count() > self._budget:
            raise ValueError('oversize footprint')
        if e.bit_count() < self._budget or e & x:
            return None
        if e and e not in self._edges:
            raise ValueError('undeclared full footprint')
        candidates = self._locations(f & ~e) & (x | e)
        return next(_bits(candidates))
