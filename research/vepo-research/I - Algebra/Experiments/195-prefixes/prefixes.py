"""Prefix-free public values and two aligned private fields for exact union."""
from broadcast import Broadcast, _check, _count, _window


def bits(size):
    return (size-1).bit_length()


def volume(x, y):
    return 1 << (bits(x)+bits(y))


def optimize(down, chain, masks, cap=256, budget=3000000):
    """Minimum dyadic volume with fixed off-chain coloring."""
    a = _check(down, chain, cap)
    l, r = masks
    if l & r or (l | r) & a or l | r | a != (1 << len(down))-1:
        raise ValueError("expected disjoint cover")
    cost = _count(down)
    calls = 0

    def pack(i, j):
        nonlocal calls
        _, free = _window(down, chain, i, j)
        x, y = free & l, free & r
        if max(cost(x), cost(y)) > cap:
            return None
        dp = {cost(x): (cost(y), 0)}
        for v in chain[i:j-1]:
            bit = 1 << v
            dx, dy = cost(x | bit)-cost(x), cost(y | bit)-cost(y)
            nxt = {}
            for u, (w, chosen) in dp.items():
                calls += 2
                if calls > budget:
                    raise OverflowError("packing budget")
                if u+dx <= cap:
                    nxt[u+dx] = min(nxt.get(u+dx, (cap+1, 0)), (w, chosen | bit))
                if w+dy <= cap:
                    nxt[u] = min(nxt.get(u, (cap+1, 0)), (w+dy, chosen))
            dp = nxt
            if not dp:
                return None
        return min((volume(u, w), chosen) for u, (w, chosen) in dp.items())

    paths = {0: (0, 0, (), l)}
    for i in range(len(chain)+1):
        size, n, keep, left = paths[i]
        for j in range(i+1, len(chain)+2):
            step = pack(i, j)
            if step is None:
                if j == i+1:
                    raise ValueError("infeasible original chain")
                break
            charge, extra = step
            dest = keep + ((chain[j-1],) if j <= len(chain) else ())
            candidate = (size+charge, n+1, dest, left | extra)
            if j not in paths or candidate < paths[j]:
                paths[j] = candidate
    size, n, keep, left = paths[len(chain)+1]
    right = ((1 << len(down))-1) ^ left ^ sum(1 << v for v in keep)
    return size, keep, (left, right), calls


def improve(down, chain, masks, cap=256, budget=20000):
    """Try to reduce unrounded volume, breaking ties by dyadic volume."""
    from collections import Counter
    from itertools import combinations
    from progress import _bits

    a = _check(down, chain, cap)
    l, r = masks
    if l & r or (l | r) & a or l | r | a != (1 << len(down))-1:
        raise ValueError("expected disjoint cover")
    cost = _count(down)
    windows = Counter(_window(down, chain, i, i+1)[1] for i in range(len(chain)+1))
    order = sorted(windows, key=cost, reverse=True)

    def score(left, right):
        p = q = 0
        for w in order:
            x, y = cost(w & left), cost(w & right)
            if max(x, y) > cap:
                return None
            p += windows[w]*x*y
            q += windows[w]*volume(x, y)
        return p, q

    vertices = [1 << i for i in _bits(l | r)]
    calls = 0
    value = score(l, r)
    if value is None:
        raise ValueError("infeasible split")
    while True:
        best = value, 0
        for n in (1, 2):
            for change in combinations(vertices, n):
                calls += 1
                if calls > budget:
                    raise OverflowError("flip budget")
                v = sum(change)
                z = score(l ^ v, r ^ v)
                if z is not None:
                    best = min(best, (z, v))
        value, v = best
        if not v:
            return (l, r), value, calls
        l ^= v
        r ^= v


class Prefixes:
    """Public prefix followed by left then right. Assumes valid reports."""
    def __init__(self, down, chain, masks, cap=256):
        self.codec = Broadcast(down, chain, masks, cap)
        self.widths = [tuple(bits(len(p[1])) for p in pair)
                       for _, pair in self.codec.windows]
        charges = [1 << (u+v) for u, v in self.widths]
        self.volume = sum(charges)
        self.width = bits(self.volume)
        self.base = [0]*len(charges)
        self.tags = {}
        offset = 0
        for i in sorted(range(len(charges)), key=charges.__getitem__, reverse=True):
            assert offset % charges[i] == 0
            self.base[i] = offset
            self.tags[self.width-sum(self.widths[i]), offset // charges[i]] = i
            offset += charges[i]

    def public(self, word):
        if not 0 <= word < 1 << self.width:
            raise ValueError("outside word")
        for length in range(self.width+1):
            key = length, word >> (self.width-length)
            if key in self.tags:
                return self.tags[key]
        raise ValueError("unused prefix")

    def pack(self, tag, left, right):
        return self.base[tag] | (left << self.widths[tag][1]) | right

    def unpack(self, word):
        i = self.public(word)
        u, v = self.widths[i]
        return i, (word >> v) & ((1 << u)-1), word & ((1 << v)-1)

    def encode(self, ideal):
        return self.pack(*self.codec.encode(ideal))

    def decode(self, word):
        return self.codec.decode(self.unpack(word))

    def merge(self, x, y):
        return self.pack(*self.codec.merge(self.unpack(x), self.unpack(y)))
