"""Coordinate-monotone routes between two indexed projections."""

import argparse
from collections import defaultdict
import json

from line_edits import read_snapshot
from migration_check import require
from order_blocks import Work
from source_ordinal import Atlas, quotient
from splice_pack import cost, pack, partial, sequential, tie
from splice_proof import discover, files
from visit_route import REFS
from waypoint import Routes, replay


def project(start, end, clauses):
    """Classify witnesses on the face where agreements stay fixed."""
    changed = start ^ end
    active = []
    for row in clauses:
        if any(abs(x) not in changed and (abs(x) in start) == (x > 0) for x in row):
            continue
        old = [abs(x) for x in row if abs(x) in changed and (abs(x) in start) == (x > 0)]
        new = [abs(x) for x in row if abs(x) in changed and (abs(x) in end) == (x > 0)]
        require(old and new)
        active.append((old, new))
    return changed, active


def library(V, L, tests):
    """Add cheap whole-file moves to the proved groups and all singletons."""
    groups = defaultdict(set)
    for i in V:
        for f in L[i]:
            groups[f].add(i)
    full = set((frozenset(r) for r in groups.values() if files(r, L) <= 8))
    extra = set((frozenset(r) for r in tests)) | {frozenset([v]) for v in V}
    key = lambda r: (-len(r), sorted(r))
    return sorted(full, key=key) + sorted(extra - full, key=key)


def block(A, B, masks):
    """Bits for moves that lose every old witness without adding any new one."""
    m = -1
    for x in A:
        m &= masks[x]
    for x in B:
        m &= ~masks[x]
    return m


def mask_table(V, T):
    masks = {x: 0 for x in V}
    for i, t in enumerate(T):
        for x in t:
            masks[x] |= 1 << i
    return masks


def splice(D, R, L, T, masks, w, *, width=8):
    """Advance one end at a time. Concatenate the two arms around the final jump."""
    live = set(D)
    arms = [[], []]
    rows = [(set(a), set(b)) for a, b in R]
    active = (1 << len(T)) - 1
    while files(live, L) > width:
        ban = [0, 0]
        for a, b in rows:
            ban[0] |= block(a, b, masks)
            ban[1] |= block(b, a, masks)
        w.charge('block', sum((len(a) + len(b) for a, b in rows)))
        while True:
            choices = active & ~(ban[0] & ban[1])
            if not choices:
                raise ValueError('incomplete menu')
            bit = choices & -choices
            active ^= bit
            step = T[bit.bit_length() - 1] & live
            if step:
                break
        side = int(bool(ban[0] & bit))
        arms[side].append(step)
        updated = []
        for a, b in rows:
            left, right = (b, a) if side else (a, b)
            if right & step:
                continue
            left -= step
            require(left)
            updated.append((a, b))
        rows = updated
        live -= step
    return arms[0] + ([live] if live else []) + arms[1][::-1]


def verify_route(D, R, P, L):
    t = {v: i for i, row in enumerate(P) for v in row}
    require(t.keys() == D and sum(map(len, P)) == len(D))
    require(all((0 < files(r, L) <= 8 for r in P)))
    require(all((max((t[a] for a in A)) >= min((t[b] for b in B)) for A, B in R)))


def packed(changed, active, labels, seed=None):
    """Try a witness order. A resource limit here leaves the certified route intact."""
    graph = {v: set() for v in changed}
    if seed is not None:
        timings = {v: i for i, row in enumerate(seed) for v in row}
    for old, new in active:
        if seed is None:
            graph[old[0]].add(new[0])
        else:
            graph[max(old, key=timings.get)].add(min(new, key=timings.get))
    work = Work()
    try:
        result = tie(graph, {i: labels[i] for i in changed}, work)
        if result is None:
            return None
        dag, blocks, skipped = result
        dag, blocks = partial(dag, blocks, labels, skipped, work)
        return pack(dag, blocks, labels, work)
    except OverflowError:
        return None


class Direct:
    """Use the same representatives and patch API as waypoint.Routes."""

    def __init__(self, routes):
        self.routes = routes
        atlas = routes.atlas
        self.labels = routes.labels
        self.original = {}
        for j, stream in enumerate(atlas.streams):
            for g, _ in stream:
                if g:
                    self.original[abs(g)] = {j}
        rep, self.clauses = quotient(atlas.ids, atlas.clauses, Work())
        require(rep == atlas.rep and self.original.keys() == atlas.ids)
        self.proof = Work()
        tests = discover(self.labels, self.clauses, self.proof)
        self.groups = len(tests)
        self.menu = library(routes.variables, self.labels, tests)
        self.masks = mask_table(routes.variables, self.menu)

    def verify(self, start, end, steps):
        """Lift the route and check each original clause and affected file."""
        atlas = self.routes.atlas
        require(start <= self.routes.variables and end <= self.routes.variables)
        groups = defaultdict(set)
        for i, v in atlas.rep.items():
            groups[v].add(i)
        before = {i for i, v in atlas.rep.items() if v in start}
        after = {i for i, v in atlas.rep.items() if v in end}
        changed, rows = project(before, after, atlas.clauses)
        require(all(group and group <= self.routes.variables for group in steps))
        expanded = [set().union(*(groups[v] for v in group)) for group in steps]
        verify_route(changed, rows, expanded, self.original)

    def between(self, start, end):
        for selected in (start, end):
            require(selected <= self.routes.variables)
            self.routes.atlas.validate(self.routes.expand(selected))
        changed, active = project(start, end, self.clauses)
        count = files(changed, self.labels)
        if count <= 8:
            steps = [changed] if changed else []
        else:
            first = packed(changed, active, self.labels)
            if first is not None and cost(first, self.labels) == ((count+7)//8, count):
                steps = first
            else:
                seed = splice(changed, active, self.labels, self.menu, self.masks, Work())
                candidates = [first, sequential(seed, self.labels),
                              packed(changed, active, self.labels, seed)]
                steps = min((p for p in candidates if p is not None),
                            key=lambda p: cost(p, self.labels))
        self.verify(start, end, steps)
        return steps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pair", type=int, nargs=2, default=[0, 10**12])
    args = parser.parse_args()
    atlas = Atlas(*(read_snapshot(ref) for ref in REFS))
    r = Routes(atlas)
    engine = Direct(r)
    start, end = map(r.target, args.pair)
    route = engine.between(start, end)
    result = replay(r, start, route, end)
    prefix = engine.between(set(), r.adversary)
    suffix = engine.between(r.adversary, r.variables)
    hard = replay(r, set(), prefix + suffix, r.variables, (len(prefix), r.adversary))
    require(hard["batches"] == 38)
    print(json.dumps(dict(mapping=atlas.mapping, groups=engine.groups, proof=engine.proof,
                          pair=args.pair, direct=result, hard=hard), sort_keys=True))


if __name__ == "__main__":
    main()
