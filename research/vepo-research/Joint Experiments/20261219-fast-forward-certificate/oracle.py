"""Exhaustive validation of a query-local fast-forward certificate."""
from collections import deque
from itertools import product
import json


def closure_frontier(parents, inputs):
    reach = []
    for row in parents:
        reach.append(set(row).union(*(reach[parent] for parent in row)))
    distinct = list(dict.fromkeys(inputs))
    return [head for head in distinct if all(head not in reach[other] for other in distinct)]


def examined_frontier(fetch, inputs, *, probe):
    distinct = list(dict.fromkeys(inputs))
    cached = {}
    visits = {"probe": 0, "exhaustive": 0}
    if len(distinct) == 1:
        return distinct, cached, visits, "single"

    def row(vertex):
        if vertex not in cached:
            cached[vertex] = fetch(vertex)
        return cached[vertex]

    if probe:
        head = distinct[0]
        remaining = set(distinct[1:])
        seen = {head}
        frontier = deque([head])
        while frontier:
            child = frontier.popleft()
            visits["probe"] += 1
            for parent in row(child):
                remaining.discard(parent)
                if parent not in seen:
                    seen.add(parent)
                    frontier.append(parent)
            if not remaining:
                return [head], cached, visits, "certificate"

    seen = set(distinct)
    frontier = deque(distinct)
    nonmaximal = set()
    while frontier:
        child = frontier.popleft()
        visits["exhaustive"] += 1
        for parent in row(child):
            nonmaximal.add(parent)
            if parent not in seen:
                seen.add(parent)
                frontier.append(parent)
    return [head for head in distinct if head not in nonmaximal], cached, visits, "exhausted"


def report(parents, inputs):
    eager, rows, _, _ = examined_frontier(parents.__getitem__, inputs, probe=False)
    actual, cached, visits, branch = examined_frontier(parents.__getitem__, inputs, probe=True)
    expect = closure_frontier(parents, inputs)
    assert actual == eager == expect and len(cached) <= len(rows), (parents, inputs, actual, expect)
    return {"frontier": actual, "eager_reads": len(rows), "probe_reads": len(cached),
            "visits": visits, "branch": branch}


def main():
    edges = [(child, parent) for child in range(5) for parent in range(child)]
    samples = 0
    totals = {"eager_reads": 0, "probe_reads": 0, "probe_visits": 0, "fallback_visits": 0,
              "certificates": 0, "strictly_fewer_reads": 0}
    words = [word for length in range(1, 4) for word in product(range(5), repeat=length)]
    for mask in range(1 << len(edges)):
        parents = [[] for _ in range(5)]
        for bit, (child, parent) in enumerate(edges):
            if mask >> bit & 1:
                parents[child].append(parent)
        for word in words:
            row = report(parents, word)
            totals["eager_reads"] += row["eager_reads"]
            totals["probe_reads"] += row["probe_reads"]
            totals["probe_visits"] += row["visits"]["probe"]
            if row["branch"] == "exhausted":
                totals["fallback_visits"] += row["visits"]["exhaustive"]
            totals["certificates"] += row["branch"] == "certificate"
            totals["strictly_fewer_reads"] += row["eager_reads"] > row["probe_reads"]
            samples += 1
    chain = [[]] + [[i - 1] for i in range(1, 128)]
    controls = dict(near=report(chain, [127, 126]), reversed=report(chain, [126, 127]),
                    disconnected=report([[], [], []], [2, 0, 1]))

    def unstable(vertex):
        if vertex == 0:
            raise LookupError("unavailable parent row")
        return [0]

    for name, mode in [("eager", False), ("early", True)]:
        try:
            result = examined_frontier(unstable, [1, 0], probe=mode)
            controls["unavailable_" + name] = result[0]
        except LookupError as error:
            controls["unavailable_" + name] = str(error)
    assert controls["unavailable_eager"] == "unavailable parent row"
    assert controls["unavailable_early"] == [1]
    print(json.dumps(dict(samples=samples, totals=totals, controls=controls), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
