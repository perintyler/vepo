"""One executable repair for a family of guarded tree transactions."""
from collections import defaultdict

from divide import finish
from guards import Guard, Leaf, Original, Plan, Region, _roots, compose, prefixes
from realize import possible
from supports import contained


def _scratch(targets, forced):
    """Find one spare common address, returning (path, occupied) or None."""
    cones = [set(t.roots) for t in targets]
    candidates = sorted(set.union(*cones))
    outputs = [dict(t.outputs) for t in targets]
    leaves = set().union(*outputs)
    for r in candidates:
        if not all(contained((r,), cone) for cone in cones):
            continue
        if contained((r,), forced) or not leaves.isdisjoint(prefixes(r)):
            continue
        if r in leaves:
            if all(r in out for out in outputs) and r not in Region(forced):
                return r, True
            continue
        blocked = Region(tuple(leaves)+forced)
        j = 0
        while r+b'/'+str(j).encode() in blocked:
            j += 1
        return r+b'/'+str(j).encode(), False
    return None


def _guards(p, inputs, s):
    test = inputs.get(s, Guard.ABSENT)
    region, outputs = p
    if s not in region:
        return {test}
    value = outputs.get(s)
    if value is None:
        return {Guard.ABSENT, Guard.ANY}
    if isinstance(value, Leaf):
        return {value, Guard.PRESENT, Guard.ANY}
    if isinstance(test, Leaf):
        return {test}
    return {Guard.PRESENT, Guard.ANY}

def solve(cases):
    """Return an executable Plan or None if no common right factor exists."""
    cases = tuple(cases)
    if not cases:
        return Plan()
    forced, images, inputs, outputs = set(), [], [], []
    for p, t in cases:
        whole = finish(p, t)
        if whole is None:
            return None
        tests = dict(whole.inputs)
        forced.update(set(t.roots)-set(p.roots))
        forced.update(q for q, _ in whole.updates())
        forced.update(q for q, v in p.outputs if isinstance(v, Original)
                      and isinstance(tests.get(q), Leaf))
        images.append((Region(p.roots), dict(p.outputs)))
        inputs.append(tests)
        outputs.append(dict(t.outputs))
    roots = _roots(forced)
    if any(not contained(roots, t.roots) for _, t in cases):
        return None
    region = Region(roots)
    sources = sorted(s for s in set().union(*inputs) if s in region)
    targets = sorted(s for s in set().union(*outputs) if s in region)
    if (tuple(sources) != _roots(sources) or tuple(targets) != _roots(targets)
            or any(not contained((s,), roots) for s in sources+targets)):
        return None
    ins, out = {}, {}
    available = defaultdict(list)
    for s in sources:
        options = set.intersection(*(_guards(p, tests, s)
                                    for p, tests in zip(images, inputs)))
        if not options:
            return None
        if Guard.PRESENT in options:
            ins[s] = Guard.PRESENT
            column = tuple(row.get(s, Original(s)) for _, row in images)
            available[column].append(s)
        elif Guard.ANY in options:
            ins[s] = Guard.ANY
        elif Guard.ABSENT not in options:
            ins[s] = next(iter(options))
    for t in targets:
        column = tuple(row.get(t) for row in outputs)
        if None in column:
            return None
        if isinstance(column[0], Leaf) and len(set(column)) == 1:
            out[t] = column[0]
        elif available[column]:
            out[t] = Original(available[column].pop())
        else:
            return None

    def plan():
        return Plan(roots, tuple(sorted(ins.items())), tuple(sorted(out.items())))

    x = plan()
    if not possible(x):
        spare = _scratch([t for _, t in cases], roots)
        if spare is None:
            return None
        q, occupied = spare
        roots = _roots((*roots, q))
        if occupied:
            ins[q], out[q] = Guard.PRESENT, Original(q)
        x = plan()
    if not possible(x) or any(compose(p, x) != t for p, t in cases):
        raise AssertionError("invalid shared repair")
    return x
