"""Optimal flat programs for disjoint open chains via edge-disjoint trails."""
from collections import Counter, defaultdict, deque
from dataclasses import dataclass

from guards import Guard, Leaf, Original, compile_edits, delete, move, put
from realize import validate


@dataclass(frozen=True)
class Arc:
    start: Leaf
    end: Leaf
    files: tuple[bytes, ...]


@dataclass(frozen=True)
class Solution:
    atoms: tuple
    trails: tuple


def compress(plan):
    live = validate(plan)
    old, new = dict(plan.inputs), dict(plan.outputs)
    if old.keys() != set(plan.roots) or new.keys() != set(plan.roots):
        raise ValueError("expected full flat rows")
    if any(p not in live and not isinstance(v, Leaf) for p, v in old.items()):
        raise ValueError("expected exact residual inputs")
    succ = {v.path: p for p, v in new.items() if isinstance(v, Original)}
    needed, optional = [], []
    for p in plan.roots:
        if isinstance(new[p], Original):
            continue
        names = [p]
        while names[-1] in succ:
            names.append(succ[names[-1]])
        arc = Arc(new[p], old[names[-1]], tuple(names))
        (needed if len(names) > 1 else optional).append(arc)
    if sum(len(a.files) for a in needed+optional) != len(plan.roots):
        raise ValueError("closed survivor cycle")
    return needed, optional


def _join(x, y, optional):
    adj = defaultdict(list)
    for a in optional:
        adj[a.start].append(a)
    queue, parent = deque([x.end]), {x.end: None}
    while queue:
        p = queue.popleft()
        if p == y.start:
            path = [y]
            while p != x.end:
                path.append(parent[p])
                p = path[-1].start
            return (x, *reversed(path))
        for a in adj[p]:
            if a.end not in parent:
                parent[a.end] = a
                queue.append(a.end)
    return None

def decompose(arcs):
    """Use every arc once. Route imbalance through an artificial vertex."""
    undirected, adj = defaultdict(list), defaultdict(list)
    net = Counter()
    for a in arcs:
        undirected[a.start].append(a.end)
        undirected[a.end].append(a.start)
        adj[a.start].append((a.end, a))
        net[a.start] += 1
        net[a.end] -= 1
    seen = set()
    for root in net:
        if root in seen:
            continue
        stack, balanced = [root], True
        while stack:
            v = stack.pop()
            if v in seen:
                continue
            seen.add(v)
            stack.extend(undirected[v])
            if net[v]:
                balanced = False
                if net[v] > 0:
                    adj[None].extend([(v, None)] * net[v])
                else:
                    adj[v].extend([(None, None)] * -net[v])
        if balanced:
            adj[None].append((root, None))
            adj[root].append((None, None))
    stack, back = [(None, None)], []
    while stack:
        v, a = stack[-1]
        if adj[v]:
            stack.append(adj[v].pop())
        else:
            stack.pop()
            back.append(a)
    trails, path = [], []
    for a in reversed(back):
        if a is not None:
            path.append(a)
        elif path:
            trails.append(tuple(path))
            path = []
    return tuple(trails)


def emit(plan, optional, trails):
    used = {a for path in trails for a in path}
    atoms = []
    for path in trails:
        names = [p for a in path for p in a.files]
        atoms.append(delete(names[-1], path[-1].end))
        tests = {a.files[-1]: a.end for a in path}
        for j in range(len(names)-2, -1, -1):
            p = names[j]
            atoms.append(move(p, names[j+1], tests.get(p, Guard.PRESENT)))
        atoms.append(put(names[0], path[0].start, Guard.ABSENT))
    for a in optional:
        if a not in used:
            atoms.append(put(a.files[0], a.start, a.end))
    if compile_edits(atoms) != plan:
        raise AssertionError("non-equivalent witness")
    return Solution(tuple(atoms), trails)


def minimum(plan):
    """Linear graph search for two chains, exponential in connectors otherwise."""
    needed, optional = compress(plan)
    best = decompose(needed)
    if len(needed) == 2 and len(best) > 1:
        x, y = needed
        joined = _join(x, y, optional) or _join(y, x, optional)
        if joined:
            best = (joined,)
    elif len(needed) > 2 and len(best) > 1:
        for mask in range(1, 1 << len(optional)):
            choice = [a for j, a in enumerate(optional) if (mask >> j) & 1]
            trails = decompose(needed+choice)
            if len(trails) < len(best):
                best = trails
                if len(best) == 1:
                    break
    return emit(plan, optional, best)
