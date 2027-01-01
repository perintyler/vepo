"""Check all five lexicographic bounds for the pinned item migration."""

from functools import cache
import json
from pathlib import Path

from attachment_check import check
from item_family import recover, relation, segments
from line_edits import read_snapshot
from migration_check import require
from order_blocks import Work
from visit_route import REFS


HERE = Path(__file__).parent


def components(graph, work):
    """Kosaraju's algorithm without recursion."""
    work.charge("graph", len(graph) + sum(map(len, graph.values())))
    reverse = {v: [] for v in graph}
    for i, row in graph.items():
        for j in row:
            reverse[j].append(i)

    def search(adj, order):
        seen = set()
        for i in order:
            if i in seen:
                continue
            stack = [(i, False)]
            result = []
            while stack:
                v, exiting = stack.pop()
                if exiting:
                    result.append(v)
                elif v not in seen:
                    seen.add(v)
                    stack.append((v, True))
                    stack.extend((j, False) for j in adj[v])
            yield result

    finished = [v for row in search(graph, graph) for v in row]
    return list(search(reverse, reversed(finished)))


def implications(labels, clauses, work):
    """Propagate all singleton assumptions in parallel, once per polarity."""
    graph = {i: set() for i in labels}
    for sign in (1, -1):
        active = {i: 1 << i for i in labels}
        rules = []
        for c in clauses:
            require(c and min(c) < 0 < max(c))
            out = [v*sign for v in c if v*sign > 0]
            if len(out) == 1:
                rules.append((out[0], [-v*sign for v in c if v*sign < 0]))
        changed = True
        while changed:
            changed = False
            work.charge("rules", len(rules))
            for i, conditions in rules:
                seeds = -1
                for j in conditions:
                    seeds &= active[j]
                if seeds & ~active[i]:
                    active[i] |= seeds
                    changed = True
        work.charge("inferred", sum(m.bit_count() for m in active.values()), 500_000)
        for i, mask in active.items():
            while mask:
                j = (mask & -mask).bit_length() - 1
                mask &= mask - 1
                # A false seed j forcing false i means i implies j.
                a, b = (j, i) if sign > 0 else (i, j)
                graph[a].add(b)
    return graph


def substitute(labels, clauses, single, work):
    """Identify all switches on each path restricted to one visit."""
    work.charge("mapping", len(labels) + len(clauses))
    first = {}
    rep = {i: first.setdefault(p, i) if p in single else i for i, p in labels.items()}
    reduced = set()
    for c in clauses:
        row = {rep[v] if v > 0 else -rep[-v] for v in c}
        if not any(-v in row for v in row):
            reduced.add(tuple(sorted(row)))
    return {i: labels[i] for i in set(rep.values())}, reduced, rep


def minimum_hits(cores, work):
    """Enumerate the entire minimum layer of the supplied finite set system."""
    @cache
    def solve(todo):
        work.charge("memo", 1, 50_000)
        if not todo:
            return {frozenset()}
        first = min(todo, key=lambda r: (len(r), tuple(sorted(r))))
        answers = set()
        for p in sorted(first):
            branch = solve(tuple(r for r in todo if p not in r))
            work.charge("options", len(branch), 200_000)
            answers.update(a | {p} for a in branch)
        k = min(map(len, answers))
        return {a for a in answers if len(a) == k}

    return sorted(solve(tuple(frozenset(c) for c in cores)), key=lambda q: sorted(q))


def profiles(labels, clauses, cores, width, revisited, work):
    paths = set(labels.values())
    graph = implications(labels, clauses, work)

    def peak(ids, adj):
        return max(len({ids[i] for i in row}) for row in components(adj, work))

    require(peak(labels, graph) == width)

    def forced(single):
        ids, reduced, rep = substitute(labels, clauses, single, work)
        adj = {i: set() for i in ids}
        for i, row in graph.items():
            adj[rep[i]].update(rep[j] for j in row)
        for c in reduced:
            if len(c) == 2:
                adj[-c[0]].add(c[1])
        return peak(ids, adj)

    for core in cores:
        require(core and all(type(p) is int and p in paths for p in core))
        require(forced(set(core)) > width)
    solutions = minimum_hits(cores, work)
    require(0 < len(solutions) <= 5000 and len(solutions[0]) == revisited)
    work["minimum_sets"] = len(solutions)
    survivors = [u for u in solutions if forced(paths-u) <= width]
    require(survivors)
    return survivors


def reachable(graph, work):
    result = {}
    for i in graph:
        seen = {i}
        stack = [i]
        while stack:
            u = stack.pop()
            work.charge("bfs", len(graph[u]))
            for v in graph[u]:
                if v not in seen:
                    stack.append(v)
                    seen.add(v)
        result[i] = seen
        work.charge("reach", len(seen), 200_000)
    return result


def visit_bounds(ids, reach, width, work):
    """An overfull inclusive interval forces strict order on its endpoints."""
    order = {}
    strict = set()
    for i, row in reach.items():
        for j in row:
            if ids[i] != ids[j]:
                continue
            work.charge("interval", len(row))
            load = len({ids[x] for x in row if j in reach[x]})
            order[i, j] = int(load > width)
            if load > width:
                strict.add((i, j))
    sources = {a for a, _ in strict}
    middle = sources & {b for _, b in strict}
    require(middle)
    return order, ids[min(middle)]


def ranks(ids, order, counts, work):
    first = {i: 0 for i in ids}
    last = {i: counts[p]-1 for i, p in ids.items()}
    changed = True
    while changed:
        changed = False
        work.charge("passes", len(order))
        for (i, j), delta in order.items():
            if first[j]+delta > first[i]:
                first[i] = first[j]+delta
                changed = True
            if last[i]-delta < last[j]:
                last[j] = last[i]-delta
                changed = True
            require(first[i] <= last[i] and first[j] <= last[j])
    return first, last


def companion(graph, weights, anchor, width, occupancy, work):
    """Lower bound for a component requiring at least one extra visit."""
    reach = reachable(graph, work)
    heavy = {i for i in reach[anchor] if anchor in reach[i]}
    require(len(heavy) < occupancy)
    costs = []
    for i in graph.keys()-heavy:
        group = {k for k in reach[anchor] | reach[i] if anchor in reach[k] or i in reach[k]}
        if len(group) == len({f for f, t in group}) <= width:
            costs.append(sum(weights[j] for j in group))
    require(costs)
    return min(costs)


def payload(labels, clauses, streams, free, result, work):
    """Condition on the verified revisit, write and batch optima."""
    width = result["peak"]
    files = set(labels.values())
    ids, reduced, _ = substitute(labels, clauses, files-free, work)
    reach = reachable(implications(ids, reduced, work), work)
    order, third = visit_bounds(ids, reach, width, work)
    require(third in free)
    counts = {p: 1 + int(p in free) + int(p == third) for p in files}
    require(sum(counts.values()) == result["writes"])
    require((result["writes"] + width-1)//width == result["batches"])
    first, last = ranks(ids, order, counts, work)
    graph = {}
    weights = {}
    for p, n in counts.items():
        for t in range(n):
            graph[p, t] = {(p, k) for k in range(t)}
            if t == n-1:
                weights[p, t] = sum(len(b) for g, b in streams[p] if g >= 0)
            else:
                weights[p, t] = sum(len(b) for g, b in streams[p] if
                                    g == 0 or (g < 0 and first[-g] > t)
                                    or (g > 0 and last[g] <= t))
    for i, row in reach.items():
        graph[ids[i], last[i]].update((ids[j], first[j]) for j in row)
    occupancy = result["writes"] - width*(result["batches"]-1)
    # A proof hint for these two pinned projections. Membership is verified.
    anchor = (104, 1)
    require(anchor in graph)
    return companion(graph, weights, anchor, width, occupancy, work)


def prove(old, new, plan, cores):
    result = check(old, new, plan)
    work = Work()
    paths, switches, streams = segments(old, new, work)
    clauses = relation(old, new, paths, streams, work)
    recover(switches, streams, clauses, plan)
    require(work["prefix_keys"] == result["prefix_keys"])
    require(work["obligations"] == result["obligations"])
    labels = dict(enumerate(switches, 1))
    require(len(set(switches)) == result["paths"])
    choices = profiles(labels, clauses, cores, result["peak"], result["revisited"], work)
    bounds = [payload(labels, clauses, streams, free, result, work) for free in choices]
    require(min(bounds) == result["peak_bytes"])
    return dict(route=result, switches=len(labels), clauses=len(clauses),
                survivors=len(choices), payload_bounds=bounds, proof_work=work)


def main():
    plan = json.loads((HERE / "attached.json").read_bytes())
    cores = json.loads((HERE / "proof_cores.json").read_bytes())
    result = prove(*(read_snapshot(ref) for ref in REFS), plan, cores)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
