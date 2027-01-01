"""Incremental validation with rollback and an exact cost model."""
from functools import lru_cache

from chunks import Recognizer
from progress import _bits


class Checker:
    """The authoritative assignment starts empty. A rejected toggle has no effect."""
    def __init__(self, down, tree):
        self.machine = Recognizer(down, tree)
        self.selected = 0
        n = self.machine.n
        self.parents = [None]*len(self.machine.sizes)
        self.values = [0]*n
        for parent, step in enumerate(self.machine.steps, start=n):
            l, r, stride, table = step
            self.parents[l] = self.parents[r] = parent
            self.values.append(table[self.values[l]*stride+self.values[r]])

    def toggle(self, job):
        n = self.machine.n
        if not 0 <= job < n:
            raise ValueError("unknown job")
        i = job
        v = (1-self.values[job]) if self.machine.sizes[job] == 2 else 0
        work = 0
        staged = []
        while v != self.values[i]:
            staged.append((i, v))
            parent = self.parents[i]
            if parent is None:
                break
            l, r, stride, table = self.machine.steps[parent-n]
            a = v if l == i else self.values[l]
            b = v if r == i else self.values[r]
            v = table[a*stride+b]
            work += 1
            if v < 0:
                return False, work
            i = parent
        self.selected ^= 1 << job
        for j, value in staged:
            self.values[j] = value
        return True, work


def events(down, trace):
    """Return a function of the domain counting its live message changes."""
    n = len(down)
    full = (1 << n)-1
    if sorted(trace) != list(range(n)):
        raise ValueError("expected a permutation")
    prefix = 0
    times = [0]*n
    for k, j in enumerate(trace):
        times[j] = 1 << k
        prefix |= 1 << j
        if down[j] & ~prefix:
            raise ValueError("trace must respect prerequisites")
    earlier = [sum(times[i] for i in _bits(x)) for x in down]
    later = [sum(times[i] for i, x in enumerate(down) if x >> j & 1) for j in range(n)]

    @lru_cache(50000)
    def count(s):
        if s < 0 or s & ~full:
            raise ValueError("unknown job")
        inside = sum(times[i] for i in _bits(s))
        triggers = 0
        for j in _bits(full ^ s):
            first = later[j] & inside
            last = earlier[j] & inside
            triggers |= first & -first
            if last:
                triggers |= 1 << (last.bit_length()-1)
        return triggers.bit_count()
    return count


def optimize(order, height, count, budget=100000):
    """Minimum eager refresh cost on a single-insertion trace."""
    n = len(order)
    if not n or sorted(order) != list(range(n)) or height < (n-1).bit_length():
        raise ValueError("bad order or height")
    prefix = [0]
    for i in order:
        prefix.append(prefix[-1] | (1 << i))
    calls = 0

    @lru_cache(None)
    def solve(i, j, h):
        nonlocal calls
        cost = count(prefix[j] ^ prefix[i])
        if i+1 == j:
            return cost, order[i]
        cap = 1 << (h-1)
        best = None
        for k in range(max(i+1, j-cap), min(j-1, i+cap)+1):
            calls += 1
            if calls > budget:
                raise OverflowError("split budget")
            x, a = solve(i, k, h-1)
            y, b = solve(k, j, h-1)
            if best is None or x+y+cost < best[0]:
                best = x+y+cost, (a, b)
        return best

    cost, tree = solve(0, n, min(height, n-1))
    return cost-count(prefix[-1]), tree, calls
