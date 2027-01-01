"""Subcubic vertex cover as robust verification on short token paths."""

from dataclasses import dataclass

from choose import Choices
from lifetimes import History
from surgery import compile_index


def edge_order(graph):
    """Order a simple subcubic graph with at most two runs per vertex."""
    edges = []
    adj = {}
    for edge in graph:
        u, v = edge
        if type(u) is not int or type(v) is not int or u == v:
            raise ValueError('expected distinct integer endpoints')
        u, v = sorted((u, v))
        edges.append((u, v))
        adj.setdefault(u, set()).add(v)
        adj.setdefault(v, set()).add(u)
    if len(edges) != len(set(edges)) or any(len(row) > 3 for row in adj.values()):
        raise ValueError('expected simple subcubic graph')
    if not edges:
        return ()
    dummy = min(adj)-1
    odds = {x for x in adj if len(adj[x]) % 2}
    adj[dummy] = odds
    for x in odds:
        adj[x].add(dummy)
    stack = [dummy]
    walk = []
    while stack:
        x = stack[-1]
        if adj[x]:
            y = min(adj[x])
            adj[x].remove(y)
            adj[y].remove(x)
            stack.append(y)
        else:
            walk.append(stack.pop())
    result = [tuple(sorted((a, b))) for a, b in zip(walk, walk[1:])
              if dummy not in (a, b)]
    result.extend((a, b) for a, b in edges if b in adj[a])
    assert sorted(result) == sorted(edges)
    return tuple(result)


@dataclass(frozen=True)
class Paths:
    """Each edit overwrites a physical slot with zero, even on a no-op."""
    edges: tuple
    tokens: tuple
    writes: tuple
    order: tuple

    def index(self):
        """Compile a one-hot layout pair with the same rank paths via 96."""
        ranks = sorted({r for _, _, r in self.edges})
        layout = [(r, 0, sum(t == r for a, b, t in self.edges)) for r in ranks]
        choices = Choices()
        root = choices.weight(ranks, 1, 1)
        storage = [e[j] for j in range(2) for e in self.edges]
        return compile_index(layout, layout, choices, root, {r: r for r in ranks},
                             storage=storage)

    def incidence(self):
        touched = [[] for _ in self.tokens]
        for i, (a, b, _) in enumerate(self.edges):
            touched[a].append(i)
            touched[b].append(i)
        return tuple(tuple(v) for v in touched)

    def baseline(self):
        touched = self.incidence()
        return len({i for slot in self.writes for i in touched[slot]})

    def history(self):
        touched = self.incidence()
        status = [self.tokens[a] == self.tokens[b] for a, b, _ in self.edges]
        return History([r for a, b, r in self.edges], touched, status,
                       (touched[j] for j in self.writes))


def vertex_paths(graph):
    order = edge_order(graph)
    if not order:
        raise ValueError('at least one edge required')
    incident = {}
    for t, e in enumerate(order, 1):
        for v in e:
            incident.setdefault(v, []).append(t)
    n, m = len(incident), len(order)
    tokens, tests, writes = [], [], []
    opens = [[] for _ in range(m+1)]
    closes = [[] for _ in range(m+1)]
    clear = [[] for _ in range(m+1)]

    def single(rank, bad=False):
        pos = len(tokens)
        tokens.extend([int(bad), 0])
        tests.append((pos, pos+1, rank))
        return pos

    for times in incident.values():
        x = single(0)
        opens[times[0]].append(x)
        closes[times[-1]].append(x)
        gaps = [(a+1, b-1) for a, b in zip(times, times[1:]) if b > a+1]
        assert len(gaps) <= 1
        if gaps:
            a, b = gaps[0]
            tokens.extend([1, 0])
            tests.extend([(x+1, x+2, 0), (x+2, x+3, m+2-a)])
            clear[b].append(x+2)
    B = n+1
    credits = [single(r, True) for r in range(m+2) for _ in range(B)]
    for t in range(1, m+1):
        p = m+1-t
        fillers = [single(p) for _ in range(B*(p+1)-1)]
        writes.extend(opens[t]+fillers+fillers+closes[t]+clear[t])
    writes.extend(credits)
    return Paths(tuple(sorted(tests, key=lambda e: e[2])), tuple(tokens),
                 tuple(writes), order)
