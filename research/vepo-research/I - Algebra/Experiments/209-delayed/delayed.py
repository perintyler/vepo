"""Fewest changes in direct add-only evidence under independently stale reads."""
from functools import lru_cache

from channels import Channels
from ports import Ports
from progress import _bits
from residuals import upsets


def hit(edges, limit=100000):
    """Minimum hitting set, removing redundant supersets at every search."""
    calls = 0

    @lru_cache(None)
    def solve(rows):
        nonlocal calls
        calls += 1
        if calls > limit:
            raise OverflowError("cover budget")
        reduced = []
        for r in rows:
            if not any(not x & ~r for x in reduced):
                reduced.append(r)
        if not reduced:
            return 0
        if not reduced[0]:
            raise ValueError("empty constraint")
        forced = sum(r for r in reduced if r.bit_count() == 1)
        if forced:
            return forced | solve(tuple(r for r in reduced if not r & forced))
        choices = {}
        for i in _bits(reduced[0]):
            b = 1 << i
            choices[tuple(r for r in reduced if not r & b)] = b
        return min((b | solve(rest) for rest, b in choices.items()),
                   key=lambda x: (x.bit_count(), x))

    return solve(tuple(sorted(set(edges), key=lambda x: (x.bit_count(), x)))), calls


class Evidence:
    """Install separate change times per recipient. Only add-only execution is safe."""
    def __init__(self, down, owners, trace):
        base = Channels(down, owners, trace)
        self.owners = tuple(owners)
        self.teams = base.masks
        self.ports = Ports(down)
        self.up = upsets(down)
        self.rank = {v: i for i, v in enumerate(trace)}
        self.prefix = []
        for i, a in enumerate(owners):
            self.prefix.append(sum(1 << j for j in _bits(self.teams[a])
                                   if self.rank[j] <= self.rank[i]))
        self.rows = {r: set() for r in self.teams}
        for j, r in enumerate(owners):
            for p in _bits(self.ports.parents[j] & ~self.teams[r]):
                edge = self._edge(j, p, r)
                if edge is not None:
                    self.rows[r].add(edge)
        self.schedule = {}
        self.calls = 0
        for r, rows in self.rows.items():
            self.schedule[r], steps = hit(rows, 100000-self.calls)
            self.calls += steps

    def _latest(self, mask):
        if not mask:
            return 0
        return self.prefix[max(_bits(mask), key=self.rank.__getitem__)]

    def _edge(self, j, p, r):
        cone = self.up[p]
        x = self.ports.down[j] ^ (1 << j)
        while True:
            if x & cone & self.teams[r]:
                return None
            added = 0
            for mask in self.teams.values():
                if mask & cone & x:
                    added |= self._latest(mask & x)
            larger = x | self.ports.lower(added)
            if x == larger:
                break
            x = larger
        edge = 0
        for mask in self.teams.values():
            if mask & cone & x:
                first = min(_bits(mask & cone & x), key=self.rank.__getitem__)
                edge |= (mask & x & ~self.prefix[first]) | (1 << first)
        return edge

    def message(self, r, a, own):
        """Report the downward closure of a subset of completed local jobs."""
        if r == a or own < 0 or own & ~self.teams[a]:
            raise ValueError("invalid sender projection")
        if self._latest(own) == own:
            own = self._latest(own & self.schedule[r])
        return self.ports.lower(own)

    def permits(self, j, own, messages):
        evidence = self.ports.lower(own)
        for m in messages:
            evidence |= m
        return not own >> j & 1 and not self.ports.parents[j] & ~evidence

    def monotone(self):
        """One minimum schedule for label maps monotone in sender progress."""
        rows = {r: set() for r in self.teams}
        for j, r in enumerate(self.owners):
            for a, mask in self.teams.items():
                direct = mask & self.ports.parents[j]
                if a == r or not direct:
                    continue
                last = max(_bits(direct), key=self.rank.__getitem__)
                end = self._latest(self.ports.down[j] & mask)
                rows[r].add((end & ~self.prefix[last]) | (1 << last))
        return {r: hit(v)[0] for r, v in rows.items()}


class Monotone(Evidence):
    """Publish only positively certified conjunctions of direct prerequisites."""
    def __init__(self, down, owners, trace):
        super().__init__(down, owners, trace)
        self.schedule = self.monotone()
        self.tests = {}
        for j, r in enumerate(owners):
            for a, mask in self.teams.items():
                direct = mask & self.ports.parents[j]
                if a == r or not direct:
                    continue
                last = max(_bits(direct), key=self.rank.__getitem__)
                all_need = down[j] & mask
                end = self._latest(all_need)
                window = (end & ~self.prefix[last]) | (1 << last)
                point = window & self.schedule[r]
                self.tests.setdefault((r, a), []).append((direct, all_need, point & -point))

    def message(self, r, a, own):
        if r == a or own < 0 or own & ~self.teams[a]:
            raise ValueError("invalid sender projection")
        proof = 0
        for direct, all_need, point in self.tests.get((r, a), ()):
            if not direct & ~own and (point & own or not all_need & ~own):
                proof |= direct
        return proof
