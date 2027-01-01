"""Shortest exact flat tree scripts under atomic guarded put, delete and move."""

from collections import defaultdict, deque
from dataclasses import dataclass

from guards import Guard, Leaf, compile_edits, delete, move, prefixes, put


def _routes(old, new):
    """Augment from the identity on common slots. Preserve both common sides."""
    common = old.keys() & new.keys()
    left = {p: p for p in common}
    right = left.copy()
    destinations = defaultdict(list)
    for p in sorted(new):
        destinations[new[p]].append(p)
    for start in sorted(old.keys()-common):
        queue = deque([start])
        seen = {}
        while queue:
            p = queue.popleft()
            for q in ([p] if p in common else []) + destinations[old[p]]:
                if q in seen:
                    continue
                seen[q] = p
                if q in right:
                    queue.append(right[q])
                else:
                    while q is not None:
                        p = seen[q]
                        prev = left.get(p)
                        left[p] = q
                        right[q] = p
                        q = prev
                    queue.clear()
                    break
    routes = []
    for p in sorted(old.keys()-common):
        if p in left:
            chain = [p]
            while chain[-1] in left:
                chain.append(left[chain[-1]])
            routes.append(chain)
    return routes


def _cycle(old, new):
    """Find a cycle of labels old[p] -> new[p] by peeling sinks."""
    incoming = defaultdict(list)
    outgoing = defaultdict(set)
    for p in old:
        outgoing[old[p]].add(p)
        incoming[new[p]].append(p)
    live = set(old)
    stack = [v for v in incoming if not outgoing[v]]
    while stack:
        for p in incoming[stack.pop()]:
            live.remove(p)
            v = old[p]
            outgoing[v].remove(p)
            if not outgoing[v]:
                stack.append(v)
    if not live:
        return []
    start = old[min(live)]
    path = []
    seen = {}
    while start not in seen:
        seen[start] = len(path)
        p = min(outgoing[start])
        path.append(p)
        start = new[p]
    return path[seen[start]:]


@dataclass(frozen=True)
class Script:
    atoms: tuple
    matching: int
    overhead: int


def shortest(plan, scratch):
    """Supply a usable typed constant for temporary occupancy if needed."""
    old, new = dict(plan.inputs), dict(plan.outputs)
    roots = set(plan.roots)
    if (not (old.keys() | new.keys()) <= roots
            or any(a in roots for p in roots for a in prefixes(p))
            or any(not isinstance(v, Leaf) for v in (*old.values(), *new.values(), scratch))):
        raise ValueError("expected flat exact plan and scratch leaf")
    common = old.keys() & new.keys()
    holes = sorted(roots-old.keys()-new.keys())
    routes = _routes(old, new)
    matching = len(common)+len(routes)
    overhead = 0
    done = set()
    atoms = []

    def route(source, target, value):
        """Either end may be missing. Consume remaining vacancy obligations."""
        p = source
        for q in holes:
            atoms.append(put(q, value, Guard.ABSENT) if p is None else move(p, q, value))
            p = q
        holes.clear()
        if target is None:
            atoms.append(delete(p, value))
        elif p is None:
            atoms.append(put(target, value, Guard.ABSENT))
        else:
            atoms.append(move(p, target, value))

    for chain in routes:
        done.update(chain)
        for p, q in zip(chain[-2::-1], chain[:0:-1]):
            route(p, q, old[p])
    for p in sorted(old.keys()-common-done):
        route(p, None, old[p])
    for p in sorted(new.keys()-common-done):
        route(None, p, new[p])
    if holes:
        cycle = _cycle(old, new)
        if cycle:
            done.update(cycle)
            p = cycle[0]
            final = holes.pop()
            route(p, final, old[p])
            for q in cycle[1:]:
                route(q, p, old[q])
                p = q
            route(final, p, new[p])
        else:
            route(None, None, scratch)
            overhead = 1
    for p in sorted(common-done):
        atoms.append(put(p, new[p], old[p]))
    if compile_edits(atoms) != plan:
        raise ValueError("noncanonical or inconsistent target")
    return Script(tuple(atoms), matching, overhead)
