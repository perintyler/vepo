"""Price pre-write validation evidence in a union-compatible recovery report."""

from progress import _bits


def _pack(value, mask):
    return sum(((value >> i) & 1) << j for j, i in enumerate(_bits(mask)))


def _spread(value, mask):
    return sum(((value >> j) & 1) << i for j, i in enumerate(_bits(mask)))


class Preflight:
    """At least t checks at the all-tested cut. Prefer singleton groups, then index."""
    def __init__(self, groups, t):
        singles = 0
        large = []
        full = 0
        for g in groups:
            if g <= 0 or g & full:
                raise ValueError("expected disjoint nonempty masks")
            if g.bit_count() == 1:
                singles |= g
            else:
                large.append(g)
            full |= g
        if not 0 <= t <= full.bit_count():
            raise ValueError("invalid target")
        self.full = full
        self.singles = singles
        self.large = tuple(large)
        self.keep = singles
        for i in _bits(full ^ singles):
            if self.keep.bit_count() >= t:
                break
            self.keep |= 1 << i
        self.pure = 1 << self.keep.bit_count()
        self.size = self.pure
        if self.keep != full:
            self.size += ((1 << len(large))-1) << singles.bit_count()

    def _parts(self, tag):
        if not 0 <= tag < self.size:
            raise ValueError("unknown tag")
        if tag < self.pure:
            return _spread(tag, self.keep), 0
        active, single = divmod(tag-self.pure, 1 << self.singles.bit_count())
        return _spread(single, self.singles), active+1

    def _encode(self, tests, active):
        if active and self.keep != self.full:
            return self.pure + ((active-1) << self.singles.bit_count()) + _pack(tests, self.singles)
        return _pack(tests, self.keep)

    def label(self, tests, writes):
        if min(tests, writes) < 0 or tests & ~self.full or writes & ~tests:
            raise ValueError("invalid progress")
        active = 0
        for i, g in enumerate(self.large):
            if writes & g:
                if g & ~tests:
                    raise ValueError("unchecked block")
                active |= 1 << i
        return self._encode(tests, active)

    def merge(self, left, right):
        a, x = self._parts(left)
        b, y = self._parts(right)
        return self._encode(a | b, x | y)

    def bypass(self, tag):
        tests, active = self._parts(tag)
        return tests | sum(self.large[i] for i in _bits(active))
