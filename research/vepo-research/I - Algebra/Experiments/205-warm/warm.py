"""Optimal labels for receiver-assisted local union under a valid-state promise."""
from cutrank import family
from overlaps import graph, color
from ports import Ports, Label
from chunks import Key
from progress import _bits
from residuals import upsets


class Warm:
    def __init__(self, down, team, rows=1000000, pairs=4000000, budget=250000):
        p = self.ports = Ports(down)
        self.team = team
        if team < 0 or team & ~p.full:
            raise ValueError("unknown job")
        self.other = p.full ^ team
        out = p.borders(team)[0]
        up = upsets(down)
        codes, self.rows = family((down[i] & (out | self.other) for i in _bits(team)), rows)
        self.keys = [Label(s & self.other, s & out) for s in sorted(codes)]
        self.intervals = []
        for u, v in self.keys:
            blocked = 0
            for j in _bits(out & ~v):
                blocked |= up[j]
            self.intervals.append(Key(u, blocked & self.other))
        self.edges = graph(self.intervals, pairs)
        self.clique, self.colors = grouped(self.edges, self.intervals)
        self.calls = 0
        if len(self.clique) < max(self.colors)+1:
            if len(self.keys) > 150:
                raise OverflowError("large coloring has a gap")
            self.colors, self.calls = color(self.edges, budget)
        self.index = dict(zip(self.keys, self.colors))
        self.groups = [[] for _ in range(max(self.colors)+1)]
        for i, c in enumerate(self.colors):
            self.groups[c].append(i)

    def encode(self, x):
        return self.index[self.ports.encode(self.team, x)]

    def resolve(self, label, y):
        if not 0 <= label < len(self.groups) or y < 0 or y & ~self.other:
            raise ValueError("invalid input")
        for i in self.groups[label]:
            need, blocked = self.intervals[i]
            if not need & ~y and not blocked & y:
                return i
        raise ValueError("unreachable label")

    def merge(self, left, right, y):
        a = self.keys[self.resolve(left, y)]
        b = self.keys[self.resolve(right, y)]
        return self.index[self.ports.union(a, b)]

    def permits(self, label, y, target):
        need, blocked = self.intervals[self.resolve(label, y)]
        return (target >= 0 and not target & ~self.other
                and not need & ~target and not blocked & target
                and not self.ports.lower(target) & self.other & ~target)


def grouped(edges, intervals):
    """Greedy certificates using repeated neighborhoods of identical intervals."""
    groups = {}
    for i, k in enumerate(intervals):
        groups.setdefault(k, []).append(i)
    order = sorted(groups.values(), key=lambda g: -edges[g[0]].bit_count())
    colors = [-1]*len(edges)
    classes = []
    for group in order:
        for i in group:
            for j, mask in enumerate(classes):
                if not edges[i] & mask:
                    break
            else:
                j = len(classes)
                classes.append(0)
            colors[i] = j
            classes[j] |= 1 << i
    clique = []
    for group in order:
        current = list(group)
        candidates = edges[group[0]] & ~sum(1 << i for i in group)
        while candidates:
            g = max((v for v in order if candidates >> v[0] & 1),
                    key=lambda v: (edges[v[0]] & candidates).bit_count())
            current.extend(g)
            candidates &= edges[g[0]] & ~sum(1 << i for i in g)
        if len(current) > len(clique):
            clique = current
    return clique, tuple(colors)
