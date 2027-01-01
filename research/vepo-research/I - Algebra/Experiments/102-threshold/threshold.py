"""Exact rank interface for independent single-pending verification games."""

from functools import cache
from math import inf

from single import Single, _bits


class Threshold(Single):
    """Fixed cuts on a common rank scale, plus exact local choices.

    The rank universe is the set of ranks in the input, followed by inf.
    Use unused tests to include any extra ranks needed across components.
    fixed() omits bit zero (always fixed) and returns one bit per finite
    rank, in order, denoting whether the NEXT cut is fixed. See THRESHOLD.md.
    """

    def __init__(self, ranks, footprints, budget, *, work=None):
        ranks = tuple(ranks)
        super().__init__(ranks, footprints, budget, work=work)
        self.cuts = tuple(sorted(set(ranks))) + (inf,)
        self._limit = (1 << len(self.cuts)) - 1
        self._tail = tuple(self._mask(i for i, r in enumerate(ranks) if r >= t)
                           for t in self.cuts)
        self._profile = cache(self._connected)

    def _parts(self, f):
        cuts = self._limit
        parts = []
        for group in self._components(f):
            fixed, answers = self._profile(group)
            self.work['intersections'] += 1
            cuts &= fixed
            parts.append(answers)
        return cuts, parts

    def _combine(self, f, j, cuts, parts):
        s = (cuts & ((1 << (j + 1)) - 1)).bit_length() - 1
        allowed = self._tail[s]
        for answers in parts:
            allowed |= answers[s]
        return allowed & ~f

    def _connected(self, f):
        self.work['states'] += 1
        first = min(self.ranks[i] for i in _bits(f))
        gate = self._tail[self.cuts.index(first)]
        children = [(e, *self._parts(f & ~e)) for e in self._edges if e & f]
        fixed = 1
        answers = [self._all & ~f]
        for j, cut in enumerate(self.cuts[1:], 1):
            self.work['rows'] += 1
            # A subset able to lower this cut also suffices in the parent.
            if any(not (cuts >> j & 1) for _, cuts, _ in children):
                answers.append(answers[-1])
                continue
            allowed = (gate | self._tail[j]) & ~f
            external = first < cut
            for e, cuts, parts in children:
                self.work['moves'] += 1
                child = self._combine(f & ~e, j, cuts, parts)
                if not e & child:
                    allowed &= e | child
                    external = False
            if external:
                answers.append(answers[-1])
            else:
                fixed |= 1 << j
                answers.append(allowed)
        return fixed, tuple(answers)

    def fixed(self, failed):
        """Exact summary for external pending locations and disjoint peers."""
        return self._parts(self._mask(failed))[0] >> 1

    def _locations(self, f):
        return self._combine(f, len(self.cuts) - 1, *self._parts(f))

    def at(self, failed, cut):
        """Safe pending locations given an immediate discharge at rank >= cut."""
        f = self._mask(failed)
        j = self.cuts.index(cut)
        return frozenset(_bits(self._combine(f, j, *self._parts(f))))
