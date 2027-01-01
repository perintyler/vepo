from fractions import Fraction
from functools import cache


def _bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def _choose_component(edges, costs, chances):
    vertices = sorted(set().union(*edges))
    indexes = {vertex: index for index, vertex in enumerate(vertices)}
    incident = [0] * len(vertices)
    for index, edge in enumerate(edges):
        for vertex in edge:
            incident[indexes[vertex]] |= 1 << index

    prices = [costs[vertex] for vertex in vertices]
    probabilities = [chances[vertex] for vertex in vertices]
    numerators = [p.numerator for p in probabilities]
    denominators = [p.denominator for p in probabilities]

    @cache
    def scale(available):
        """Common denominator for outcome probabilities on available vertices."""
        if not available:
            return 1
        vertex = (available & -available).bit_length() - 1
        return denominators[vertex] * scale(available ^ (1 << vertex))

    @cache
    def solve(available, active):
        """Return the optimal action index and cost scaled by scale(available)."""
        if not available or not active:
            return None, 0

        remaining = available
        components = []
        while remaining:
            seed = remaining & -remaining
            connected = seed
            touched = incident[seed.bit_length() - 1] & active
            remaining ^= seed
            if not touched:
                continue
            pending = remaining
            while pending:
                vertex = pending & -pending
                pending ^= vertex
                adjacent = incident[vertex.bit_length() - 1] & active
                if adjacent & touched:
                    connected |= vertex
                    remaining ^= vertex
                    if adjacent & ~touched:
                        touched |= adjacent
                        pending = remaining
            components.append((connected, touched))

        denominator = scale(available)
        if components != [(available, active)]:
            best = None
            total = 0
            for connected, touched in components:
                vertex, cost = solve(connected, touched)
                if best is None or vertex < best:
                    best = vertex
                total += cost * (denominator // scale(connected))
            return best, total

        best = None
        best_cost = None
        for vertex in _bits(available):
            unchecked = available ^ (1 << vertex)
            _, hit_cost = solve(unchecked, active & ~incident[vertex])
            _, miss_cost = solve(unchecked, active)
            hit_weight = numerators[vertex]
            miss_weight = denominators[vertex] - hit_weight
            candidate = (
                prices[vertex] * denominator
                + hit_weight * hit_cost
                + miss_weight * miss_cost
            )
            if best_cost is None or candidate < best_cost:
                best = vertex
                best_cost = candidate
        return best, best_cost

    available = (1 << len(vertices)) - 1
    active = (1 << len(edges)) - 1
    action, cost = solve(available, active)
    solve.cache_clear()
    return vertices[action], Fraction(cost, scale(available))


def choose(edges, costs, chances, findings):
    """Pick an optimal next check and return its expected remaining cost."""
    parents = {}

    def root(vertex):
        while vertex != parents[vertex]:
            parents[vertex] = parents[parents[vertex]]
            vertex = parents[vertex]
        return vertex

    residual = set()
    for edge in edges:
        if any(findings.get(vertex) == "hit" for vertex in edge):
            continue
        unchecked = frozenset(vertex for vertex in edge if vertex not in findings)
        if not unchecked or unchecked in residual:
            continue
        residual.add(unchecked)
        first = next(iter(unchecked))
        parents.setdefault(first, first)
        for vertex in unchecked:
            parents.setdefault(vertex, vertex)
            parents[root(vertex)] = root(first)

    components = {}
    for edge in residual:
        components.setdefault(root(next(iter(edge))), []).append(edge)

    best = None
    total = Fraction(0)
    for component in components.values():
        vertex, cost = _choose_component(component, costs, chances)
        if best is None or vertex < best:
            best = vertex
        total += cost
    return best, total
