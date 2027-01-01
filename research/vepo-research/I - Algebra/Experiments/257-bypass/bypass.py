"""Sharp small-alphabet boundary for static directed timing."""
from dataclasses import dataclass, field


def two(masks):
    """At most three channels. Bit 4 collects every nonempty job for joint readers."""
    if any(m < 0 or m > 3 for m in masks.values()):
        raise ValueError("expected two file bits")
    return ({a: m | (4 if m else 0) for a, m in masks.items()},
            {a: m | (4 if m == 3 else 0) for a, m in masks.items()})


@dataclass
class Example:
    parents: list = field(default_factory=list)
    masks: dict = field(default_factory=dict)
    weights: dict = field(default_factory=dict)
    roles: dict = field(default_factory=dict)

    def vertex(self):
        self.parents.append([])
        return len(self.parents)-1

    def edge(self, a, b, m, w):
        if a >= b or (a, b) in self.masks:
            raise ValueError("not a simple topological arc")
        self.parents[b].append(a)
        self.masks[a, b] = m
        self.weights[a, b] = w
        return a, b

    def block(self, a, m, w, role):
        mid = self.vertex()
        self.roles[self.edge(a, mid, m, w)] = role
        return mid

    def finish(self, mid, b):
        a, = self.parents[mid]
        self.roles[self.edge(mid, b, self.masks[a, mid], self.weights[a, mid])] = self.roles[a, mid]

    def check_snapshots(self):
        bits = {-1: 0}
        for j, row in enumerate(self.parents):
            for i in row:
                val = bits[i] ^ self.masks[i, j]
                if bits.setdefault(j, val) != val:
                    raise ValueError("join")
        return bits[len(self.parents)-1]


def bypass(n):
    if not 1 <= n <= 24:
        raise ValueError("size")
    g = Example()
    rows = [[] for _ in range(n)]
    for i in range(n):
        a = g.block(-1, 1, 2, ('A', i))
        hub = g.vertex()
        g.finish(a, hub)
        h = g.block(-1, 4, 2, ('H', i))
        join = g.vertex()
        g.finish(h, join)
        g.edge(hub, join, 0, 0)
        rows[i].append(g.block(join, 3, 1, ('D', i)))
        for j in range(n):
            if j != i:
                rows[j].append(g.block(hub, 4, 2, ('H', j)))
    ends = []
    for i, row in enumerate(rows):
        join = g.vertex()
        for mid in row:
            g.finish(mid, join)
        ends.append(g.block(join, 6, 1, ('B', i)))
    sink = g.vertex()
    for mid in ends:
        g.finish(mid, sink)
    return g


def channels(g, precise):
    write, read = dict.fromkeys(g.masks, 0), dict.fromkeys(g.masks, 0)
    for e, (role, i) in g.roles.items():
        group = 2 << i if precise else 2
        read[e] = 1 if role in ('A', 'D') else group
        write[e] = read[e]
        if role == 'D' or precise and role == 'A':
            write[e] |= group
    return write, read
