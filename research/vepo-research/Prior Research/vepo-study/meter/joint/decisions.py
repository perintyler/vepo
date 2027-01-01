"""Four exact queries over one immutable contribution graph."""
from typing import NamedTuple


class Decisions(NamedTuple):
    counts: tuple[int, int, int]
    best: int | None
    repair: int | None
    selected: tuple[int, ...]


def evaluate(compiled, weights, origin):
    """Count P/U/F, optimize passing utility and proximity, count passing selections.

    Supply the (initial, graph) pair from frontier.layers. The origin and
    the signed utilities can change between evaluations of the same graph.
    """
    initial, graph = compiled
    n = len(graph)
    if len(weights) != n or origin < 0 or origin.bit_length() > n:
        raise ValueError("origin or weights outside this graph")

    rank = {"P": 0, "U": 1, "F": 2}
    start = [0, 0, 0]
    start[rank[initial]] = 1
    counts = {0: start}
    # A path's utility, negative distance and negative mask are all additive.
    # Only a passing prefix can ever yield a passing solution.
    best = {0: (0, 0)} if initial == "P" else {}
    repair = {0: (0, 0, 0)} if initial == "P" else {}
    prefixes = []

    for bit, edges in enumerate(graph):
        prefixes.append({src: ways[0] for src, ways in counts.items() if ways[0]})
        following = {}
        top = {}
        near = {}
        for src, dst, choice, local in edges:
            severity = rank[local]
            row = following.setdefault(dst, [0, 0, 0])
            for level, count in enumerate(counts[src]):
                row[max(level, severity)] += count
            if severity or src not in best:
                continue

            value = choice * weights[bit]
            flag = choice << bit
            score, mask = best[src]
            candidate = (score + value, mask - flag)
            if dst not in top or candidate > top[dst]:
                top[dst] = candidate
            distance, score, mask = repair[src]
            delta = choice != ((origin >> bit) & 1)
            candidate = (distance - delta, score + value, mask - flag)
            if dst not in near or candidate > near[dst]:
                near[dst] = candidate
        counts, best, repair = following, top, near

    totals = tuple(counts[0])
    if not totals[0]:
        return Decisions(totals, None, None, (0,) * n)

    # A selected edge contributes every compatible prefix/suffix pair.
    selected = [0] * n
    suffix = {0: 1}
    for bit in reversed(range(n)):
        previous = {}
        for src, dst, choice, local in graph[bit]:
            if local == "P" and dst in suffix:
                ways = suffix[dst]
                previous[src] = previous.get(src, 0) + ways
                if choice:
                    selected[bit] += prefixes[bit].get(src, 0) * ways
        suffix = previous
    return Decisions(totals, -best[0][-1], -repair[0][-1], tuple(selected))
