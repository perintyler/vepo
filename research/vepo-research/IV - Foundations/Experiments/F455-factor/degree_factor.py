"""Prescribed degrees on a finite simple graph, via matching on incidence ports."""

from collections import deque


def _augment(graph, mate, root):
    """Grow one Edmonds alternating tree, contracting odd cycles in place."""
    n = len(graph)
    base = list(range(n))
    parent = [-1] * n
    outer = [False] * n
    outer[root] = True
    queue = deque([root])

    def ancestors(x):
        while True:
            x = base[x]
            yield x
            if x == root:
                break
            x = parent[mate[x]]

    def contract(a, b):
        # An edge between outer vertices closes an odd cycle. Walk from
        # each end up to the common base. Record the reverse route as well
        # so augmentation can enter the blossom through any of its vertices.
        chain = set(ancestors(a))
        common = next(x for x in ancestors(b) if x in chain)
        cycle = set()
        for x, link in ((a, b), (b, a)):
            while base[x] != common:
                y = mate[x]
                cycle.update((base[x], base[y]))
                parent[x] = link
                x, link = parent[y], y
        for x in range(n):
            if base[x] in cycle:
                base[x] = common
                if not outer[x]:
                    outer[x] = True
                    queue.append(x)

    while queue:
        x = queue.popleft()
        for y in graph[x]:
            if base[x] == base[y] or mate[x] == y:
                continue
            if outer[y]:
                contract(x, y)
            elif parent[y] == -1:
                parent[y] = x
                if mate[y] == -1:
                    # Follow the tree back through any contracted cycles.
                    while y != -1:
                        prev = parent[y]
                        following = mate[prev]
                        mate[y], mate[prev] = prev, y
                        y = following
                    return True
                partner = mate[y]
                outer[partner] = True
                queue.append(partner)
    return False


def _perfect(graph):
    mate = [-1] * len(graph)
    for root in range(len(graph)):
        if mate[root] == -1 and not _augment(graph, mate, root):
            # A perfect matching would supply an augmenting path from root
            # in its symmetric difference with the current matching.
            return None
    return mate


def factor(edges, demands):
    """Return one tuple of selected edge indices, or None if infeasible.

    Vertices are numbered by position in the tuple of nonnegative demands.
    Edges must be distinct pairs (u, v) with 0 <= u < v. A solution selects
    exactly demands[v] incident edges at each vertex v.
    """
    if type(demands) is not tuple or any(type(d) is not int or d < 0 for d in demands):
        raise ValueError("expected a tuple of nonnegative integer degrees")
    if type(edges) is not tuple:
        raise ValueError("expected a tuple of edges")
    ports = [[] for _ in demands]
    seen = set()
    for i, edge in enumerate(edges):
        if (type(edge) is not tuple or len(edge) != 2
                or any(type(x) is not int for x in edge)
                or not 0 <= edge[0] < edge[1] < len(demands) or edge in seen):
            raise ValueError("expected distinct ordered vertex pairs")
        seen.add(edge)
        u, v = edge
        ports[u].append(2 * i)
        ports[v].append(2 * i + 1)
    if sum(demands) % 2 or any(d > len(row) for row, d in zip(ports, demands)):
        return None

    # Tutte reduction. Every dummy consumes a local port. The remaining
    # ports must match across original edges, satisfying the exact degrees.
    graph = [[i ^ 1] for i in range(2 * len(edges))]
    for row, demand in zip(ports, demands):
        for _ in range(len(row) - demand):
            dummy = len(graph)
            graph.append(row)
            for port in row:
                graph[port].append(dummy)
    mate = _perfect(graph)
    if mate is None:
        return None
    return tuple(i for i in range(len(edges)) if mate[2 * i] == 2 * i + 1)
