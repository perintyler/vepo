"""One-way authorization messages under a valid-state promise."""
from typing import NamedTuple

from chunks import Key, summary
from progress import _bits
from residuals import upsets


def profiles(down, team, budget=1000000, usage=None):
    """Enumerate distinct exterior intervals. Job indices must be topological."""
    if team < 0 or team >> len(down):
        raise ValueError("bad domain")
    up = upsets(down)
    current = {Key(0, 0)}
    taken = 0
    for j in _bits(team):
        bit = 1 << j
        if down[j] >> (j+1):
            raise ValueError("expected topological order")
        taken |= bit
        nxt = set()
        budget -= len(current)
        if budget < 0:
            raise OverflowError("profile budget")
        for need, blocked in current:
            nxt.add(Key(need, (blocked | up[j]) & ~taken))
            if not blocked & bit:
                nxt.add(Key(need | (down[j] & ~taken), blocked))
        if usage is not None:
            usage.append(len(current))
        current = nxt
    return tuple(sorted(current))


def graph(keys, budget=4000000):
    n = len(keys)
    if n*(n-1)//2 > budget:
        raise OverflowError("pair budget")
    edges = [0]*n
    for i, (l, z) in enumerate(keys):
        for j in range(i):
            u, v = keys[j]
            if not (l & v or u & z):
                edges[i] |= 1 << j
                edges[j] |= 1 << i
    return edges


class Bounds(NamedTuple):
    clique: tuple
    colors: tuple


def bounds(edges):
    """Certified lower and upper bounds. Equality proves optimality."""
    n = len(edges)
    order = sorted(range(n), key=lambda i: -edges[i].bit_count())
    clique = []
    for seed in order:
        candidates = edges[seed]
        group = [seed]
        while candidates:
            i = max(_bits(candidates), key=lambda j: (edges[j] & candidates).bit_count())
            group.append(i)
            candidates &= edges[i]
        if len(group) > len(clique):
            clique = group
    classes = []
    colors = [-1]*n
    for i in order:
        for j, s in enumerate(classes):
            if not s & edges[i]:
                break
        else:
            j = len(classes)
            classes.append(0)
        classes[j] |= 1 << i
        colors[i] = j
    return Bounds(tuple(clique), tuple(colors))


def color(edges, budget=250000):
    """Exact saturation-order branch and bound, anchored at a clique."""
    clique, warm = bounds(edges)
    answer = warm
    best = max(warm)+1
    assigned = [-1]*len(edges)
    left = (1 << len(edges))-1
    for i, v in enumerate(clique):
        left ^= 1 << v
        assigned[v] = i
    calls = 0

    def visit(s, used):
        nonlocal answer, best, calls
        if used >= best or best == len(clique):
            return
        if calls >= budget:
            raise OverflowError("color budget")
        calls += 1
        if not s:
            best, answer = used, tuple(assigned)
            return
        options = []
        for v in _bits(s):
            seen = {assigned[i] for i in _bits(edges[v] & ~s)}
            options.append((len(seen), (edges[v] & s).bit_count(), v, seen))
        _, _, v, seen = max(options)
        for c in range(min(used+1, best-1)):
            if c in seen:
                continue
            assigned[v] = c
            visit(s ^ (1 << v), max(c+1, used))
            assigned[v] = -1
    visit(left, len(clique))
    return answer, calls


class Notice:
    """A label remains valid while the sending team's projection is unchanged."""
    def __init__(self, down, team, budget=250000, rows=1000000, pairs=4000000):
        self.down = down
        self.team = team
        self.other = ((1 << len(down))-1) ^ team
        usage = []
        keys = profiles(down, team, rows, usage)
        self.rows = sum(usage)
        self.edges = graph(keys, pairs)
        self.colors, self.calls = color(self.edges, budget)
        self.labels = dict(zip(keys, self.colors))
        self.groups = [[] for _ in range(max(self.colors)+1)]
        for k, c in self.labels.items():
            self.groups[c].append(k)

    def encode(self, x):
        return self.labels[summary(self.down, self.team, x)]

    def permits(self, code, current, proposed):
        """The joint current state must be valid. No peer query needed."""
        if not 0 <= code < len(self.groups) or current < 0 or current & ~self.other:
            raise ValueError("invalid label or receiver state")
        for need, blocked in self.groups[code]:
            if need & ~current or blocked & current:
                continue
            return (proposed >= 0 and not proposed & ~self.other
                    and not need & ~proposed and not blocked & proposed
                    and all(not self.down[j] & self.other & ~proposed
                            for j in _bits(proposed)))
        raise ValueError("unreachable label at this receiver state")
