"""Optimal guarded relocations of a nonempty set of unknown values."""

from dataclasses import dataclass

from guards import Guard, Original, Plan, compile_edits, move, prefixes


@dataclass(frozen=True)
class Relocation:
    plan: Plan
    steps: tuple
    cycles: int
    holes: int
    scratch: int
    peak: int


def relocate(roots, mapping, *, low_peak=False):
    """mapping[source] = target. Each source is required and preserved."""
    roots = set(roots)
    src, dst = set(mapping), set(mapping.values())
    if (not src or len(src) != len(dst) or not (src | dst) <= roots or
            any(a in roots for p in roots for a in prefixes(p))):
        raise ValueError("expected nonempty partial bijection on antichain")
    plan = Plan(tuple(sorted(roots)), tuple((p, Guard.PRESENT) for p in sorted(src)),
                tuple(sorted((q, Original(p)) for p, q in mapping.items())))
    used = set()
    chains, cycles = [], []
    for first in sorted(src-dst)+sorted(src):
        if first in used:
            continue
        path = []
        p = first
        while p in src and p not in used:
            used.add(p)
            path.append(p)
            p = mapping[p]
        (cycles if p == first else chains).append(path)
    holes = sorted(roots-src-dst)
    steps = []

    def via(points):
        steps.extend(zip(points, points[1:]))

    def finish(cycle, storage):
        steps.extend((p, mapping[p]) for p in reversed(cycle[1:]))
        steps.append((storage, mapping[cycle[0]]))

    if roots-src:
        spare = min(roots-src)
        for i, c in enumerate(cycles):
            stash = holes[i:i+1] or [spare]
            if i == len(cycles)-1 and len(holes) > len(cycles):
                stash += holes[len(cycles):]
            via([c[0]]+stash)
            finish(c, stash[-1])
        remaining = [] if cycles else holes
        for chain in chains:
            for p in reversed(chain):
                via([p]+remaining+[mapping[p]])
                remaining = []
    elif low_peak and all(len(c) == 1 for c in cycles):
        for c in cycles:
            via([c[0], c[0]+b'/x', c[0]])
    else:
        owner = min(cycles, key=len)
        p = owner[0]
        x, y = p+b'/x', p+b'/y'
        steps.append((p, x))
        for c in cycles:
            if c is not owner:
                steps.append((c[0], y))
                finish(c, y)
        if len(owner) == 1:
            steps.append((x, p))
        else:
            steps.append((owner[-1], y))
            steps.extend((q, mapping[q]) for q in reversed(owner[1:-1]))
            steps.extend([(x, mapping[p]), (y, p)])
    if compile_edits(move(p, q) for p, q in steps) != plan:
        raise AssertionError("incorrect relocation")
    extra, live, peak = set(), 0, 0
    for p, q in steps:
        live -= p not in roots
        if q not in roots:
            extra.add(q)
            live += 1
        peak = max(peak, live)
    return Relocation(plan, tuple(steps), len(cycles), len(holes), len(extra), peak)
