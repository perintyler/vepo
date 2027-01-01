"""Resolve site changes from exact group counts and paired-site parities."""

from collections import deque
from dataclasses import dataclass, field

from degree_factor import factor


def _bits(values, n):
    return (type(values) is tuple and len(values) == n
            and all(type(v) is int and v in (0, 1) for v in values))


def _witness(edges, counts, parity, fixed=None):
    """Find one explanation, optionally fixing the lower endpoint of one edge."""
    demand = list(counts)
    graph = []
    positions = []
    for i, ((u, v), odd) in enumerate(zip(edges, parity)):
        if fixed is not None and fixed[0] == i:
            demand[u] -= fixed[1]
            demand[v] -= fixed[1] ^ odd
            if demand[u] < 0 or demand[v] < 0:
                return None
            positions.append(None)
            continue
        positions.append(len(graph))
        if odd:
            # Exactly one endpoint changed. A new degree-one vertex picks it.
            extra = len(demand)
            demand.append(1)
            graph.extend(((u, extra), (v, extra)))
        else:
            # Both changed or neither did.
            graph.append((u, v))
    selected = factor(tuple(graph), tuple(demand))
    if selected is None:
        return None
    chosen = set(selected)
    return tuple(fixed[1] if j is None else int(j in chosen) for j in positions)


def _cotree(edges, variable, n):
    root = list(range(n))

    def find(x):
        while root[x] != x:
            root[x] = root[root[x]]
            x = root[x]
        return x

    for i in variable:
        u, v = edges[i]
        a, b = find(u), find(v)
        if a == b:
            yield i
        else:
            root[a] = b


@dataclass(frozen=True)
class ChangePlan:
    """Plan one verification batch for a stable snapshot.

    Each edge (u, v) names two sites, one in each group, with u < v.
    The counts cover just these sites. Read the u-site bit for each
    edge index in probes, in order. All inputs and replies are tuples.
    """

    edges: tuple[tuple[int, int], ...]
    counts: tuple[int, ...]
    parity: tuple[int, ...]
    variable: tuple[int, ...] = field(init=False)
    probes: tuple[int, ...] = field(init=False)
    _first: tuple[int, ...] = field(init=False, repr=False)

    def __post_init__(self):
        if (type(self.counts) is not tuple
                or any(type(c) is not int or c < 0 for c in self.counts)
                or type(self.edges) is not tuple or not _bits(self.parity, len(self.edges))):
            raise ValueError("expected group counts and one bit per edge")
        seen = set()
        for e in self.edges:
            if (type(e) is not tuple or len(e) != 2 or any(type(x) is not int for x in e)
                    or not 0 <= e[0] < e[1] < len(self.counts) or e in seen):
                raise ValueError("expected distinct pairs of increasing vertex IDs")
            seen.add(e)

        first = _witness(self.edges, self.counts, self.parity)
        if first is None:
            raise ValueError("inconsistent group counts and parities")
        variable = tuple(i for i, x in enumerate(first)
                         if _witness(self.edges, self.counts, self.parity, (i, 1-x)) is not None)
        object.__setattr__(self, "_first", first)
        object.__setattr__(self, "variable", variable)
        object.__setattr__(self, "probes", tuple(_cotree(self.edges, variable, len(self.counts))))

    def decode(self, replies):
        """Return endpoint bit pairs in edge order or reject inconsistent replies."""
        if not _bits(replies, len(self.probes)):
            raise ValueError("expected one integer bit per requested site")
        pending = set(self.variable).difference(self.probes)
        incident = [set() for _ in self.counts]
        left = list(self._first)
        for i, x in zip(self.probes, replies):
            left[i] = x
        residual = list(self.counts)

        def consume(i):
            u, v = self.edges[i]
            residual[u] -= left[i]
            residual[v] -= left[i] ^ self.parity[i]

        for i, (u, v) in enumerate(self.edges):
            if i in pending:
                incident[u].add(i)
                incident[v].add(i)
            else:
                consume(i)

        # Unread variable edges form a forest. At a leaf, the residual
        # count is exactly the bit on the only remaining incident edge.
        queue = deque(x for x, row in enumerate(incident) if len(row) == 1)
        while queue:
            x = queue.popleft()
            if not incident[x]:
                continue
            i = incident[x].pop()
            u, v = self.edges[i]
            y = v if x == u else u
            if residual[x] not in (0, 1):
                raise ValueError("inconsistent site replies")
            left[i] = residual[x] if x == u else residual[x] ^ self.parity[i]
            consume(i)
            incident[y].remove(i)
            if len(incident[y]) == 1:
                queue.append(y)
        if any(residual) or any(incident):
            raise ValueError("inconsistent site replies")
        return tuple((x, x ^ p) for x, p in zip(left, self.parity))
