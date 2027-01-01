"""Exact edit count versus parallel rounds for two unknown transfers."""
from dataclasses import dataclass

from guards import compile_edits
from itinerary import _join, compress, emit


@dataclass(frozen=True)
class Schedule:
    work: int
    layers: tuple

    @property
    def depth(self):
        return len(self.layers)


def pack(plan, scripts, lanes):
    """Pack independent flat chains in max(longest, ceil(work / lanes)) rounds."""
    if lanes < 1:
        raise ValueError("expected positive lane count")
    work = sum(map(len, scripts))
    height = max([len(s) for s in scripts]+[(work+lanes-1)//lanes])
    layers = [[] for _ in range(height)]
    cursor = 0
    for script in scripts:
        times = sorted((cursor+i) % height for i in range(len(script)))
        for t, atom in zip(times, script):
            layers[t].append(atom)
        cursor += len(script)
    roots = set(plan.roots)
    for layer in layers:
        names = [p for a in layer for p in a.roots]
        if (len(layer) > lanes or len(names) != len(set(names))
                or not roots.issuperset(names)):
            raise AssertionError("invalid flat layer")
    if compile_edits(a for layer in layers for a in layer) != plan:
        raise AssertionError("non-equivalent schedule")
    return Schedule(work, tuple(map(tuple, layers)))


def schedule(plan, optional, trails, lanes):
    atoms = emit(plan, optional, trails).atoms
    scripts = []
    start = 0
    for path in trails:
        stop = start + 1 + sum(len(a.files) for a in path)
        scripts.append(atoms[start:stop])
        start = stop
    scripts.extend((a,) for a in atoms[start:])
    return pack(plan, scripts, lanes)

def frontier(plan, lanes):
    """Return nondominated schedules in increasing order of primitive count."""
    needed, optional = compress(plan)
    if len(needed) != 2 or any(len(a.files) != 2 for a in needed):
        raise ValueError("expected two disjoint single transfers")
    x, y = needed
    split = schedule(plan, optional, ((x,), (y,)), lanes)
    routes = [z for z in (_join(x, y, optional), _join(y, x, optional)) if z]
    if not routes:
        return (split,)
    chain = schedule(plan, optional, (min(routes, key=len),), lanes)
    return (chain, split) if split.depth < chain.depth else (chain,)

