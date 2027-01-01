"""Optimal causal messages across multiple measured orders, correct on all orders."""
from collections import Counter
from functools import lru_cache

from channels import Channels
from ports import Ports
from progress import _bits
from residuals import upsets


def cover(rows, weights, limit):
    calls = 0

    @lru_cache(None)
    def solve(left):
        nonlocal calls
        calls += 1
        if calls > limit:
            raise OverflowError("cover search")
        if not left:
            return 0, 0
        if not left[0]:
            raise ValueError("empty constraint")
        forced = sum(e for e in left if e.bit_count() == 1)
        if forced:
            cost, mask = solve(tuple(e for e in left if not e & forced))
            return cost+sum(weights[i] for i in _bits(forced)), mask | forced
        best = None
        for i in _bits(left[0]):
            bit = 1 << i
            cost, mask = solve(tuple(e for e in left if not e & bit))
            option = (cost+weights[i], mask | bit)
            if best is None or option < best:
                best = option
        return best

    reduced = []
    for e in sorted(set(rows), key=lambda x: (x.bit_count(), x)):
        if not any(not f & ~e for f in reduced):
            reduced.append(e)
    return (*solve(tuple(reduced)), calls)


def feasible(down, words):
    """Merge ordered projections. down is transitively closed and reflexive."""
    pending = {v: down[v] ^ (1 << v) for word in words for v in word}
    for word in words:
        for u, v in zip(word, word[1:]):
            pending[v] |= 1 << u
    left = sum(1 << i for i in pending)
    while left:
        old = left
        for v, d in pending.items():
            if not d & left:
                left &= ~(1 << v)
        if left == old:
            return False
    return True


class Causal:
    def __init__(self, down, teams, traces, *, limit=100000, relax=False):
        traces = tuple(tuple(t) for t in traces)
        if not traces:
            raise ValueError("empty panel")
        for t in traces:
            self.base = Channels(down, teams, t)
        self.masks = self.base.masks
        self.ports = Ports(down)
        self.up = upsets(down)
        self.words = {}
        counts = Counter()
        for a in self.masks:
            paths = [tuple(i for i in t if teams[i] == a) for t in traces]
            self.words[a] = tuple(dict.fromkeys(paths))
            for w in paths:
                counts.update(w[:i+1] for i in range(len(w)))
        self.ids = {w: i for i, w in enumerate(counts)}
        self.nodes = self.cycles = self.cost = self.calls = 0
        self.limit = limit
        self.relax = relax
        self.rows = {r: set() for r in self.masks}
        for j, r in enumerate(teams):
            for p in _bits(self.ports.parents[j] & ~self.masks[r]):
                self._fill(r, self.up[p], down[j] ^ (1 << j), {})
        self.selected = {}
        for r, rows in self.rows.items():
            price, self.selected[r], visits = cover(rows, tuple(counts.values()), limit-self.calls)
            self.cost += price
            self.calls += visits

    def _fill(self, r, cone, x, chosen):
        self.nodes += 1
        if self.nodes > self.limit:
            raise OverflowError("closure search")
        while not x & cone & self.masks[r]:
            larger = x
            prefixes = []
            for a, mask in self.masks.items():
                need = mask & x
                if not need & cone:
                    continue
                if a not in chosen:
                    for w in self.words[a]:
                        self._fill(r, cone, x, {**chosen, a: w})
                    return
                w = chosen[a]
                for i, v in enumerate(w):
                    larger |= self.ports.down[v]
                    need &= ~(1 << v)
                    if not need:
                        prefixes.append(w[:i+1])
                        break
            if larger == x:
                break
            x = larger
        else:
            return
        if not self.relax and not feasible(self.ports.down, prefixes):
            self.cycles += 1
            return
        row = 0
        for w in prefixes:
            first = next(i for i, v in enumerate(w) if cone >> v & 1)
            for i in range(first, len(w)):
                row |= 1 << self.ids[w[:i+1]]
        self.rows[r].add(row)

    def message(self, r, word):
        """Pass a legal ordered local history. Return a mask of proven jobs."""
        w = tuple(word)
        if w in self.ids:
            while w and not self.selected[r] >> self.ids[w] & 1:
                w = w[:-1]
        return self.ports.lower(sum(1 << v for v in w))

    def permits(self, j, own, messages):
        facts = self.ports.lower(own)
        for m in messages:
            facts |= m
        return not own >> j & 1 and not self.ports.parents[j] & ~facts
