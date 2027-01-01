"""Choose the next check that minimizes expected remaining witness cost."""

from fractions import Fraction
from functools import cache


def _solve(vertices, edges, costs, chances):
    bits = {vertex: 1 << index for index, vertex in enumerate(vertices)}
    family = tuple(sorted(sum(bits[vertex] for vertex in edge) for edge in edges))
    local_costs = tuple(costs[vertex] for vertex in vertices)
    probabilities = tuple(chances[vertex] for vertex in vertices)
    miss_probabilities = tuple(1 - probability for probability in probabilities)

    initial = family

    @cache
    def solve(family):
        if not family:
            return None, Fraction(0)

        # Each support mask is the union of one connected component.
        supports = []
        for edge in family:
            joined = edge
            separate = []
            for support in supports:
                if support & edge:
                    joined |= support
                else:
                    separate.append(support)
            separate.append(joined)
            supports = separate

        if len(supports) > 1:
            results = [
                solve(tuple(edge for edge in family if edge & support))
                for support in supports
            ]
            return min(index for index, _ in results), sum(
                value for _, value in results
            )

        best_index = None
        best_value = None
        unchecked = supports[0]
        # Every finishing policy checks a singleton. Moving it to the front
        # can only save work. Use this shortcut for values, never for the
        # public first move, where another action could tie and sort earlier.
        if family != initial:
            mandatory = next((e for e in family if e & (e - 1) == 0), None)
            if mandatory is not None:
                unchecked = mandatory

        # Equal links and equal probe parameters give a transposition that
        # preserves both outcome trees. Try the lowest index in each class.
        links = set()
        while unchecked:
            bit = unchecked & -unchecked
            unchecked ^= bit
            index = bit.bit_length() - 1
            link = frozenset(e ^ bit for e in family if e & bit)
            signature = (local_costs[index], probabilities[index], link)
            if signature in links:
                continue
            links.add(signature)

            # A hit covers each incident edge. A miss removes only the vertex.
            hit = tuple(edge for edge in family if not edge & bit)
            miss = tuple(sorted({edge & ~bit for edge in family} - {0}))
            value = (
                local_costs[index]
                + probabilities[index] * solve(hit)[1]
                + miss_probabilities[index] * solve(miss)[1]
            )
            if best_value is None or value < best_value:
                best_index, best_value = index, value

        return best_index, best_value

    index, value = solve(family)
    solve.cache_clear()
    return vertices[index], value


def choose(edges, costs, chances, findings):
    """Return the lexicographically first optimal next check and its exact cost."""
    incident = {}
    residual = set()
    for edge in edges:
        if any(findings.get(vertex) == "hit" for vertex in edge):
            continue
        unchecked = frozenset(vertex for vertex in edge if vertex not in findings)
        if unchecked and unchecked not in residual:
            residual.add(unchecked)
            for vertex in unchecked:
                incident.setdefault(vertex, []).append(unchecked)

    best_vertex = None
    total = Fraction(0)
    while incident:
        pending = [next(iter(incident))]
        vertices = set()
        component_edges = set()
        while pending:
            vertex = pending.pop()
            vertices.add(vertex)
            for edge in incident.pop(vertex):
                if edge not in component_edges:
                    component_edges.add(edge)
                    # Pop queued vertices only once, even if several edges reach them.
                    for neighbor in edge:
                        if neighbor in incident and neighbor not in pending:
                            pending.append(neighbor)

        vertex, cost = _solve(sorted(vertices), component_edges, costs, chances)
        total += cost
        if best_vertex is None or vertex < best_vertex:
            best_vertex = vertex

    return best_vertex, total
