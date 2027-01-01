"""One shared chain projection and two local conditional ideal ranks."""
from functools import lru_cache

from progress import Ideals, _bits


def longest(down):
    """One longest chain in a transitively closed topological order."""
    paths = []
    for i, lo in enumerate(down):
        paths.append(max((paths[j] for j in _bits(lo ^ (1 << i))),
                         key=len, default=()) + (i,))
    return max(paths, key=len, default=())


def _window(down, chain, i, j):
    # Chain points 1..i present, j..end absent. Positions start at 1.
    lower = down[chain[i-1]] if i else 0
    upper = ((1 << len(down))-1 if j > len(chain) else
             sum(1 << v for v, lo in enumerate(down) if not lo >> chain[j-1] & 1))
    return lower, upper ^ lower


def _count(down):
    inc = [sum(1 << j for j, y in enumerate(down) if not (x >> j | y >> i) & 1)
           for i, x in enumerate(down)]

    @lru_cache(50000)
    def cost(s):
        if not s:
            return 1
        b = s & -s
        return cost(s ^ b)+cost(s & inc[b.bit_length()-1])
    return cost


def _check(down, chain, cap):
    if cap < 1 or any(not 0 <= v < len(down) for v in chain):
        raise ValueError("invalid capacity or job")
    if any(i == j or not down[j] >> i & 1 for i, j in zip(chain, chain[1:])):
        raise ValueError("expected ascending chain")
    return sum(1 << i for i in chain)


def split(down, chain, cap=256, budget=300000):
    """Exact two-part feasibility for this chain. Raise on exhaustion."""
    remaining = ((1 << len(down))-1) ^ _check(down, chain, cap)
    cost = _count(down)
    windows = sorted({_window(down, chain, i, i+1)[1] for i in range(len(chain)+1)},
                     key=lambda s: (cost(s), s), reverse=True)
    large = [x for x in windows if cost(x) > cap
             and not any(x != y and not x & ~y for y in windows)]
    order = []
    for s in large:
        order.extend(sorted((i for i in _bits(s) if i not in order),
                            key=lambda i: -sum(t >> i & 1 for t in large)))
    links = [[s for s in large if s >> i & 1] for i in order]
    calls = 0

    def go(j, left, right):
        nonlocal calls
        if j == len(order):
            return remaining ^ right, right
        bit = 1 << order[j]
        for side in range(2 if j else 1):
            calls += 1
            if calls > budget:
                raise OverflowError("split budget")
            z = bit | (left if side else right)
            if any(cost(z & s) > cap for s in links[j]):
                continue
            found = go(j+1, z if side else left, right if side else z)
            if found:
                return found
        return None

    masks = go(0, 0, 0)
    return masks, calls


def compact(down, chain, masks, cap=256, budget=1000000):
    """Minimum number of public chain states with fixed off-chain coloring."""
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
        _, chosen = min(dp.values())
        return chosen, (free & a) ^ chosen

    kept = []
    start = 0
    while start <= len(chain):
        best = None
        for j in range(start+1, len(chain)+2):
            pair = pack(start, j)
            if pair is None:
                break
            best = j, pair
        if best is None:
            raise ValueError("infeasible original chain")
        start, (x, y) = best
        if start <= len(chain):
            kept.append(chain[start-1])
        l |= x
        r |= y
    return tuple(kept), (l, r), calls


class Broadcast:
    """Conditioned ranks in a shared chain fiber. Inputs must be valid reports."""
    def __init__(self, down, chain, masks, cap=256):
        a = _check(down, chain, cap)
        l, r = masks
        if l & r or (l | r) & a or l | r | a != (1 << len(down))-1:
            raise ValueError("expected disjoint cover")
        self.down = down
        self.public = a
        self.windows = []
        for i in range(len(chain)+1):
            lo, free = _window(down, chain, i, i+1)
            parts = []
            for mask in masks:
                ix = Ideals(down, free & mask)
                if ix.size > cap:
                    raise ValueError("private register too small")
                values = tuple(ix.unrank(j) for j in range(ix.size))
                parts.append((ix.keep, values, {x: j for j, x in enumerate(values)}))
            self.windows.append((lo, parts))

    def encode(self, ideal):
        if ideal < 0 or ideal >> len(self.down) or any(
                self.down[i] & ~ideal for i in _bits(ideal)):
            raise ValueError("expected an ideal")
        i = (ideal & self.public).bit_count()
        return (i,) + tuple(tags[ideal & mask] for mask, _, tags in self.windows[i][1])

    def decode(self, report):
        i, a, b = report
        lo, parts = self.windows[i]
        return lo | parts[0][1][a] | parts[1][1][b]

    def local(self, lane, i, a, j, b):
        """Two public labels, two labels of this lane. No peer state."""
        x = self.windows[i][1][lane][1][a]
        y = self.windows[j][1][lane][1][b]
        mask, _, tags = self.windows[max(i, j)][1][lane]
        return tags[(x | y) & mask]

    def merge(self, x, y):
        i, a, b = x
        j, c, d = y
        return max(i, j), self.local(0, i, a, j, c), self.local(1, i, b, j, d)
