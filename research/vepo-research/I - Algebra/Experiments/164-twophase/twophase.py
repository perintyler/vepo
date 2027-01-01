"""Sharp work approximation at bounded parallel depth for guards.Plan."""
from collections import Counter

from eight import compile_parallel, independent
from guards import Guard, Leaf, Original, Plan, compile_edits, delete, move, prefixes, put
from realize import _parking, possible
from rounds import Schedule


def _strict(plan, targets, scratch):
    # Only proper endpoints and at least two distinct roots.
    roots = set(plan.roots)
    owner = {p: next(r for r in prefixes(p) if r in roots)
             for p in (*targets, *targets.values())}
    balance = Counter(owner[p] for p in targets)
    balance.subtract(owner[q] for q in targets.values())
    early = {r for r in roots if balance[r] < 0} or {plan.roots[0]}
    late = roots-early
    one = _parking(plan, min(late))
    two = _parking(plan, min(early))
    first, clear, middle, last = [], [], [], []
    for p, v in plan.inputs:
        if p in targets:
            continue
        if v is Guard.ANY:
            first.append(put(p, scratch))
            clear.append(delete(p, scratch))
        else:
            first.append(delete(p, v))
    for p, q in targets.items():
        x, y = p, q
        if owner[p] in early:
            x = next(one)
            first.append(move(p, x))
        if owner[q] in late:
            y = next(two)
            last.append(move(y, q))
        middle.append(move(x, y))
    last.extend(put(q, v, Guard.ABSENT) for q, v in plan.outputs if isinstance(v, Leaf))

    def probe(group):
        return ([put(r, scratch, Guard.ABSENT) for r in sorted(group)],
                [delete(r, scratch) for r in sorted(group)])

    return tuple(tuple(row) for row in
                 (first, clear, *probe(early), middle, *probe(late), last) if row)

def optimize(plan, scratch=Leaf(0o100644, b'temporary')):
    """At most twice minimum work, at most eight rounds (seven without ANY)."""
    if not possible(plan):
        return None
    targets = {v.path: q for q, v in plan.outputs if isinstance(v, Original)}
    old, new = dict(plan.inputs), dict(plan.outputs)
    direct = {r for r in plan.roots if old.get(r) is Guard.ANY
              and isinstance(new.get(r), Leaf)}
    if len(plan.roots)-len(direct) == 1 and len(targets) > 1:
        direct.remove(min(direct))
    rest = Plan(tuple(p for p in plan.roots if p not in direct),
                tuple(e for e in plan.inputs if e[0] not in direct),
                tuple(e for e in plan.outputs if e[0] not in direct))
    if (len(rest.roots) >= 2 and targets and
            not any(r in old or r in new for r in rest.roots)):
        layers = _strict(rest, targets, scratch)
    else:
        layers = compile_parallel(rest, scratch).layers
    if direct:
        overwrites = tuple(put(p, new[p]) for p in sorted(direct))
        layers = (overwrites + (layers[0] if layers else ()),) + layers[1:]
    if len(layers) > 7+(Guard.ANY in old.values()) or not all(map(independent, layers)):
        raise AssertionError("invalid depth or conflict")
    if compile_edits(a for row in layers for a in row) != plan:
        raise AssertionError("invalid program")
    return Schedule(sum(map(len, layers)), layers)
