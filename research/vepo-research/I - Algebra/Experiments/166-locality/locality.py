"""Deadline synthesis for strict transfers with preserved local values."""
from dataclasses import dataclass

from eight import independent
from guards import Guard, Leaf, compile_edits, move
from rounds import Schedule
from tiers import optimize, transport


@dataclass(frozen=True)
class Bounds:
    lower: int
    levels: tuple
    schedule: Schedule

    @property
    def exact(self):
        return self.lower == self.schedule.work


def solve(plan, deadline, scratch=Leaf(0o100644, b'temporary')):
    """Use one local survivor to perform each root test when possible."""
    result = optimize(plan, deadline, scratch)
    mapping, owners = transport(plan)
    local = {}
    for p, q in mapping.items():
        if owners[p] == owners[q]:
            local[owners[p]] = (p, q)

    # Reconstruct the chosen local token's two moves in the fresh-child
    # schedule, then use the corresponding two root probes instead.
    chosen = {p for p, _ in local.values()}
    skip = set()
    for row in result.schedule.layers:
        for atom in row:
            if atom.inputs and atom.outputs:
                p, v = atom.inputs[0]
                if v is Guard.PRESENT and p in chosen:
                    skip.add(atom)
                    chosen.remove(p)
                    chosen.add(atom.outputs[0][0])
    if len(skip) != 2*len(local):
        raise AssertionError("unexpected local trajectory")
    rows = []
    for layer in result.schedule.layers:
        keep = []
        for atom in layer:
            if atom in skip:
                continue
            r = atom.roots[0]
            if r in local:
                p, q = local[r]
                atom = move(p, r) if atom.outputs else move(r, q)
            keep.append(atom)
        if keep:
            rows.append(tuple(keep))
    work = sum(map(len, rows))
    if work != result.cost+2*(len(plan.roots)-len(local)) or not all(map(independent, rows)):
        raise AssertionError("bad local substitution")
    if compile_edits(a for row in rows for a in row) != plan:
        raise AssertionError("non-equivalent witness")
    return Bounds(result.cost, result.levels, Schedule(work, tuple(rows)))

