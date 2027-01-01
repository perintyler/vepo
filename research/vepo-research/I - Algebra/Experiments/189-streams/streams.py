"""Mergeable progress streams with deadline-constrained flag decoding."""

from progress import _bits


def lengths(forced, batches, widths):
    """Return maximum permissible header lengths in base-state order."""
    if (not forced or not widths or len(widths) != len(batches)+1 or widths[0] < 0
            or any(a > b for a, b in zip(widths, widths[1:]))):
        raise ValueError("expected ordered deadlines and a nonempty base")
    prefix = [0]
    for m in batches:
        if m < 0 or m & prefix[-1]:
            raise ValueError("batches must be disjoint")
        prefix.append(prefix[-1] | m)
    if any(x < 0 or x & ~prefix[-1] for x in forced):
        raise ValueError("unknown forced flag")
    return tuple(min(w-(s & ~f).bit_count() for w, s in zip(widths, prefix)) for f in forced)


def overhead(forced, batches, widths):
    """Least common additive increase in widths, using only integer arithmetic."""
    lens = lengths(forced, batches, widths)
    mass = sum(1 << (widths[0]-n) for n in lens)
    return max(0, (mass-1).bit_length()-widths[0])


class Stream:
    """Base states 0..N-1. Caller supplies a join function preserving forced unions."""
    def __init__(self, forced, join, batches, widths):
        self.forced = tuple(forced)
        self.join = join
        self.widths = tuple(widths)
        batches = tuple(batches)
        self.full = sum(batches)
        lens = lengths(self.forced, batches, self.widths)
        self.headers = [None]*len(lens)
        self.lookup = {}
        prior = code = 0
        for a in sorted(range(len(lens)), key=lens.__getitem__):
            n = lens[a]
            if n < 0:
                raise ValueError("infeasible deadlines")
            code <<= n-prior
            if code >= 1 << n:
                raise ValueError("infeasible deadlines")
            self.headers[a] = n, code
            self.lookup[n, code] = a
            prior = n
            code += 1
        self.lengths = sorted(set(lens))
        self.reverse = [(1 << i, d) for g, d in reversed(list(zip(batches, self.widths[1:])))
                        for i in reversed(list(_bits(g)))]

    def _slots(self, a, width):
        end = self.widths[-1]+1
        for bit, deadline in self.reverse:
            if not self.forced[a] & bit:
                end = min(end-1, deadline)
                if end <= width:
                    yield bit, width-end

    def encode(self, a, flags, width):
        if not self.widths[0] <= width <= self.widths[-1] or not 0 <= a < len(self.forced):
            raise ValueError("invalid width or base")
        if flags < 0 or flags & ~self.full or self.forced[a] & ~flags:
            raise ValueError("invalid flags")
        n, code = self.headers[a]
        word = code << (width-n)
        for bit, pos in self._slots(a, width):
            if flags & bit:
                word |= 1 << pos
        return word

    def read(self, word, width):
        """Return base, known positives and visible mask including forced flags."""
        if not self.widths[0] <= width <= self.widths[-1] or word < 0 or word >> width:
            raise ValueError("invalid wire prefix")
        for n in self.lengths:
            a = self.lookup.get((n, word >> (width-n)))
            if a is None:
                continue
            value = known = self.forced[a]
            tail = word & ((1 << (width-n))-1)
            for bit, pos in self._slots(a, width):
                known |= bit
                if tail >> pos & 1:
                    value |= bit
                    tail ^= 1 << pos
            if tail:
                raise ValueError("nonzero padding")
            return a, value, known
        raise ValueError("unknown header")

    def merge(self, x, y, width):
        a, left, _ = self.read(x, width)
        b, right, _ = self.read(y, width)
        return self.encode(self.join(a, b), left | right, width)
