"""Optimal recovery tags for arbitrary ideals of flat, path-ordered jobs."""
from guards import Plan, compose
from library import _flat, continuation


def _bits(mask):
    while mask:
        b = mask & -mask
        yield b.bit_length()-1
        mask ^= b


class Ideals:
    """Rank and unrank ideals of a suborder using reflexive transitive downsets."""
    def __init__(self, down, keep, limit=50000):
        if keep < 0 or keep >> len(down):
            raise ValueError("unknown job")
        self.down = down
        self.keep = keep
        up = [0]*len(down)
        for i in _bits(keep):
            for j in _bits(down[i] & keep):
                up[j] |= 1 << i
        self.count = {0: 1}
        self.parts = {}

        def build(s):
            if s in self.count:
                return self.count[s]
            if len(self.parts) >= limit:
                raise OverflowError("ideal state budget")
            component = todo = s & -s
            while todo:
                i = (todo & -todo).bit_length()-1
                todo ^= 1 << i
                more = (up[i] | down[i]) & s & ~component
                component |= more
                todo |= more
            if component != s:
                a, b = component, s ^ component
                self.parts[s] = (0, a, b)
                size = build(a)*build(b)
            else:
                def score(i):
                    lo, hi = (s & down[i]).bit_count(), (s & up[i]).bit_count()
                    return min(lo, hi), lo+hi
                pivot = max(_bits(s), key=score)
                a, b = s & ~up[pivot], s & ~down[pivot]
                self.parts[s] = (1 << pivot, a, b)
                size = build(a)+build(b)
            self.count[s] = size
            return size

        self.size = build(keep)

    def rank(self, mask):
        if mask < 0 or mask & ~self.keep or any(
                self.down[i] & self.keep & ~mask for i in _bits(mask)):
            raise ValueError("not an ideal of the retained suborder")

        def encode(s):
            if not s:
                return 0
            pivot, a, b = self.parts[s]
            if not pivot:
                return encode(a)*self.count[b]+encode(b)
            return self.count[a]+encode(b) if mask & pivot else encode(a)
        return encode(self.keep)

    def unrank(self, tag):
        if not 0 <= tag < self.size:
            raise ValueError("tag out of range")

        def decode(s, j):
            if not s:
                return 0
            pivot, a, b = self.parts[s]
            if not pivot:
                x, y = divmod(j, self.count[b])
                return decode(a, x) | decode(b, y)
            if j < self.count[a]:
                return decode(a, j)
            return (s ^ b) | decode(b, j-self.count[a])
        return decode(self.keep, tag)

    def lift(self, tag):
        jobs = 0
        for i in _bits(self.unrank(tag)):
            jobs |= self.down[i]
        return jobs

    def combine(self, x, y, meet=False):
        a, b = self.unrank(x), self.unrank(y)
        return self.rank(a & b if meet else a | b)


class Progress:
    """Topological exact jobs, with automatic edges between successive touches."""
    def __init__(self, jobs, edges=(), limit=50000):
        jobs = tuple(jobs)
        down = [1 << i for i in range(len(jobs))]
        for i, j in edges:
            if not 0 <= i < j < len(jobs):
                raise ValueError("expected topological edges")
            down[j] |= 1 << i
        self.first, last, keep = {}, {}, 0
        target = Plan()
        for i, job in enumerate(jobs):
            touched = _flat(job)
            fresh = touched-last.keys()
            if fresh:
                if not fresh.intersection(dict(job.updates())):
                    raise ValueError("first touch without a new change")
                keep |= 1 << i
            for r in touched:
                self.first.setdefault(r, i)
                if r in last:
                    down[i] |= 1 << last[r]
                last[r] = i
            for j in _bits(down[i] ^ (1 << i)):
                down[i] |= down[j]
            target = compose(target, job)
            if target is None:
                raise ValueError("inconsistent chronological guards")
        if _flat(target) != set(last):
            raise ValueError("requires globally incomparable roots")
        self.target = target
        self.index = Ideals(down, keep, limit)

    def tag(self, completed):
        down = self.index.down
        if completed < 0 or completed >> len(down) or any(
                down[j] & ~completed for j in _bits(completed)):
            raise ValueError("not a valid interruption")
        return self.index.rank(completed & self.index.keep)

    def repair(self, tag):
        chosen = self.index.unrank(tag)
        return continuation(self.target, {r for r, i in self.first.items() if chosen >> i & 1})
