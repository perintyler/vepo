"""Exact peak edit capacity over all subsets of lexical use obligations."""

import argparse
from collections import defaultdict
from functools import cache
from itertools import combinations, product
import json
from math import prod

from atomic_groups import union
from donor_space import Lexical
from guarded_reach import Diagram
from line_edits import read_snapshot
from map_index import labels, tables
from order_blocks import Work


def constraints(rule, domains, work):
    """For each forbidden pair store zero for permanent, else its activator bits."""
    cells = defaultdict(dict)

    def exclude(masks, bit):
        if not all(masks.values()):
            return
        (i, x), (j, y) = sorted((i, m) for i, m in masks.items() if m != rule.full)
        row = cells[i, j]
        for pair in product(labels(x & domains[i]), labels(y & domains[j])):
            work.charge("cells", 1, 100_000)
            if bit == 0 or row.get(pair) != 0:
                row[pair] = row.get(pair, 0) | bit

    for sites in rule.unique.values():
        for ((i, _), a), ((j, _), b) in combinations(sites.items(), 2):
            if i != j:
                exclude({i: a, j: b}, 0)
    if len(rule.demands) > 8192:
        raise OverflowError("use record limit")
    for h, (name, i, m) in enumerate(rule.demands):
        bad = {i: m}
        for (j, _), mask in rule.unique[name].items():
            if mask & m:
                bad[j] = bad.get(j, rule.full) & ~mask
        exclude(bad, 1 << h)
    return cells


def fold(domains, cells, work):
    """Move a to b if every prohibition on b also prohibits a, in every mask."""
    rows = [{} for _ in domains]
    for (i, j), row in cells.items():
        rows[i][j] = row
        rows[j][i] = {(b, a): m for (a, b), m in row.items()}
    remaining = list(domains)

    def dominates(i, a, b):
        for j, row in rows[i].items():
            for c in labels(remaining[j]):
                work.charge("tests", 1)
                src, dst = row.get((a, c)), row.get((b, c))
                if src == 0 or dst is None:
                    continue
                if dst == 0 or dst & ~(src or 0):
                    return False
        return True

    dirty = set(range(len(domains)))
    while dirty:
        i = min(dirty)
        dirty.remove(i)
        for a in labels(remaining[i]):
            for b in labels(remaining[i] ^ (1 << a)):
                if dominates(i, a, b):
                    remaining[i] ^= 1 << a
                    dirty.update(rows[i])
                    work.charge("folds", 1)
                    break
    return remaining


def representatives(domains, cells, work):
    """Encode vertices by the groups of records which must all be disabled."""
    if prod(m.bit_count() for m in domains) > 4096:
        raise OverflowError("residual product limit")
    restricted = {}
    incidence = defaultdict(int)
    serial = 0
    for (i, j), row in sorted(cells.items()):
        keep = {}
        for (a, b), mask in sorted(row.items()):
            if domains[i] >> a & 1 and domains[j] >> b & 1:
                keep[a, b] = mask
                for h in labels(mask):
                    incidence[h] |= 1 << serial
                serial += 1
        if keep:
            restricted[i, j] = keep
    groups = defaultdict(list)
    for h, signature in incidence.items():
        groups[signature].append(h)
    if len(groups) > 80:
        raise OverflowError("residual group limit")
    bits = [row[0] for row in groups.values()]
    for row in restricted.values():
        for ab, mask in row.items():
            row[ab] = sum(1 << i for i, h in enumerate(bits) if mask >> h & 1)

    varying = [i for i, m in enumerate(domains) if m.bit_count() > 1]
    vertices, guards = [], []
    for x in product(*(labels(m) for m in domains)):
        work.charge("table_probes", len(restricted))
        need = 0
        for (i, j), row in restricted.items():
            mask = row.get((x[i], x[j]))
            if mask == 0:
                break
            need |= mask or 0
        else:
            vertices.append(tuple(x[i] for i in varying))
            guards.append(need)
    if 0 not in guards:
        raise ValueError("no permanent representative")
    return vertices, guards, list(map(len, groups.values()))


def layers(vertices, work):
    n, width = len(vertices), len(vertices[0])
    work.charge("comparisons", width * n * (n - 1) // 2)
    edges = [[0] * n for _ in range(max(width, 1) + 1)]
    for i, x in enumerate(vertices):
        for j in range(i):
            row = edges[sum(a != b for a, b in zip(x, vertices[j]))]
            row[i] |= 1 << j
            row[j] |= 1 << i
    for k in range(1, len(edges)):
        for i in range(n):
            edges[k][i] |= edges[k-1][i]
        yield edges[k]


def project(edges, guards, work):
    """Route each active vertex to a terminal under every compatible setting."""
    by_guard = defaultdict(int)
    for i, mask in enumerate(guards):
        by_guard[mask] |= 1 << i
    owner = {}
    members = defaultdict(int)
    terminals = []
    for mask, pending in sorted(by_guard.items()):
        # Every proper submask has been assigned already.
        work.charge("subsets", len(by_guard))
        lower = union(group for m, group in by_guard.items() if m != mask and not m & ~mask)
        while pending:
            component = frontier = pending & -pending
            adjacent = 0
            while frontier:
                adjacent |= union(edges[i] for i in labels(frontier))
                frontier = adjacent & pending & ~component
                component |= frontier
            exits = adjacent & lower
            if exits:
                terminal = owner[next(labels(exits))]
            else:
                terminal = next(labels(component))
                terminals.append(terminal)
            members[terminal] |= component
            for i in labels(component):
                owner[i] = terminal
            pending ^= component

    arcs = defaultdict(set)
    if len(terminals) > 1:
        for i, adjacent in enumerate(edges):
            a = owner[i]
            for j in labels(adjacent & ~members[a] & ((1 << i) - 1)):
                b = owner[j]
                mask = guards[i] | guards[j]
                row = arcs[min(a, b), max(a, b)]
                work.charge("subsumption", 1 + len(row))
                if any(not m & ~mask for m in row):
                    continue
                work.charge("admissions", 1, 250_000)
                row.difference_update([m for m in row if not mask & ~m])
                row.add(mask)
    return terminals, arcs


def connected(terminals, arcs, guards, sizes, work):
    """Count weighted settings in which every active terminal reaches the root."""
    diagram = Diagram(len(sizes))

    @cache
    def condition(mask):
        return diagram.cube(mask, mask)

    @cache
    def negate(z):
        if z < 2:
            return 1 - z
        i, left, right = diagram.nodes[z]
        return diagram.make(i, negate(left), negate(right))

    edge = {}
    for pair, masks in sorted(arcs.items()):
        node = 0
        for mask in sorted(masks):
            node = diagram.apply(node, condition(mask), True)
        edge[pair] = node
    live = {i: 0 for i in terminals}
    live[terminals[0]] = 1
    for _ in terminals:
        work.charge("relaxations", 2 * len(edge))
        previous = live.copy()
        for (a, b), arc in edge.items():
            for i, j in ((a, b), (b, a)):
                if live[j] != condition(guards[j]):
                    step = diagram.apply(live[i], arc)
                    live[j] = diagram.apply(live[j], step, True)
        if live == previous:
            break
    else:
        raise AssertionError("reachability failed to stabilize")
    result = 1
    for i in terminals:
        required = diagram.apply(negate(condition(guards[i])), live[i], True)
        result = diagram.apply(result, required)

    # High means all records of this group are disabled, with weight one.
    suffix = [0] * (len(sizes) + 2)
    for i in range(len(sizes), 0, -1):
        suffix[i] = suffix[i + 1] + sizes[i - 1]

    @cache
    def weight(z):
        if z < 2:
            return z
        i, left, right = diagram.nodes[z]
        return ((1 << sizes[i - 1]) - 1) * below(left, i + 1) + below(right, i + 1)

    def below(z, first):
        skipped = suffix[first] - suffix[diagram.nodes[z][0]]
        return weight(z) << skipped

    count = below(result, 1)
    stats = dict(terminals=len(terminals), edges=len(arcs), nodes=len(diagram.unique),
                 reachable=weight.cache_info().currsize, apply=len(diagram.ops))
    for fn in (condition, negate, weight):
        fn.cache_clear()
    return count, stats


def distribution(domains, cells, records, work):
    remaining = fold(domains, cells, work)
    vertices, guards, sizes = representatives(remaining, cells, work)
    previous = 0
    histogram = {}
    stages = []
    for k, edges in enumerate(layers(vertices, work), 1):
        terminals, arcs = project(edges, guards, work)
        total, stats = connected(terminals, arcs, guards, sizes, work)
        stages.append(stats)
        if total < previous:
            raise AssertionError("nonmonotone capacity")
        if total > previous:
            histogram[k] = total - previous
        previous = total
        if total == 1 << sum(sizes):
            break
    if previous != 1 << sum(sizes):
        raise AssertionError("incomplete mass")
    return dict(records=records, ignored=records - sum(sizes), groups=sizes,
                vertices=len(vertices), histogram=histogram, stages=stages, work=dict(work))


def spectrum(snapshots):
    """Return exact counts on live records. Multiply by 2**ignored for all masks."""
    if not 1 <= len(snapshots) <= 16:
        raise ValueError("expected 1 to 16 donors")
    paths = sorted(set().union(*snapshots))
    if len(paths) > 160:
        raise OverflowError("path limit")
    versions = [[s.get(p, b"") for s in snapshots] for p in paths]
    work = Work()
    rule = Lexical(versions, work)
    domains, _ = tables(versions, rule.boxes)
    cells = constraints(rule, domains, work)
    return distribution(domains, cells, len(rule.demands), work)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("refs", nargs="+", help="full Git or Delta IDs")
    args = parser.parse_args()
    if len(args.refs) > 16:
        parser.error("at most 16 donors")
    result = spectrum([read_snapshot(ref) for ref in args.refs])
    print(json.dumps(dict(refs=args.refs, **result), sort_keys=True))


if __name__ == "__main__":
    main()
