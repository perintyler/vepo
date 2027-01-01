"""Eight parallel rounds suffice for every executable guarded tree plan."""
from guards import Guard, Leaf, Original, compile_edits, delete, move, prefixes, put
from realize import _parking, possible
from rounds import Schedule


def independent(layer):
    """Check cross-atom address conflicts, allowing internal ancestor moves."""
    addresses = {}
    for i, atom in enumerate(layer):
        for p, _ in atom.inputs + atom.outputs:
            if p in addresses and addresses[p] != i:
                return False
            addresses[p] = i
    return all(addresses.get(q, i) == i
               for p, i in addresses.items() for q in prefixes(p))


def compile_parallel(plan, scratch=Leaf(0o100644, b'temporary')):
    """Emit an equivalent schedule. Return None for the image obstruction."""
    if not possible(plan):
        return None
    targets = {v.path: q for q, v in plan.outputs if isinstance(v, Original)}
    roots = set(plan.roots)
    layers = []

    def add(atoms):
        layer = tuple(atoms)
        if layer:
            layers.append(layer)

    def probe(names):
        add(put(p, scratch, Guard.ABSENT) for p in names)
        add(delete(p, scratch) for p in names)

    optional = [p for p, v in plan.inputs if v is Guard.ANY]
    discarded = [(p, v) for p, v in plan.inputs if p not in targets and v is not Guard.ANY]
    first = [put(p, scratch) for p in optional]
    first.extend(delete(p, v) for p, v in discarded)
    anchored = roots.intersection(dict(plan.inputs)) | roots.intersection(dict(plan.outputs))
    constants = {p: v for p, v in plan.outputs if isinstance(v, Leaf)}
    if not targets and roots.issuperset(dict(plan.inputs)) and roots.issuperset(constants):
        old, steps, clear = dict(plan.inputs), [], []
        for p in plan.roots:
            v = old.get(p, Guard.ABSENT)
            if p in constants:
                steps.append(put(p, constants[p], v))
            elif v in (Guard.ANY, Guard.ABSENT):
                steps.append(put(p, scratch, v))
                clear.append(delete(p, scratch))
            else:
                steps.append(delete(p, v))
        add(steps)
        add(clear)
    elif not targets or len(roots) == 1:
        add(first)
        add(delete(p, scratch) for p in optional)
        if targets:
            s, = targets
            t = targets[s]
            r, = roots
            if s == r == t:
                x = next(_parking(plan, r))
                add([move(r, x)])
                add([move(x, r)])
            else:
                if s != r:
                    add([move(s, r)])
                if t != r:
                    add([move(r, t)])
        else:
            probe([q for q in plan.roots if q not in anchored])
        add(put(p, v, Guard.ABSENT) for p, v in constants.items())
    elif anchored:
        r = min(anchored)
        pool = _parking(plan, r)
        park = {p: next(pool) for p in targets}
        if r in targets:
            first.append(move(r, park[r]))
        add(first)
        add(delete(p, scratch) for p in optional)
        add(move(p, x) for p, x in park.items() if p != r)
        probe([q for q in plan.roots if q not in anchored])
        last = [move(park[p], q) for p, q in targets.items() if q != r]
        last.extend(put(q, v, Guard.ABSENT) for q, v in constants.items() if q != r)
        add(last)
        if r in constants:
            add([put(r, constants[r], Guard.ABSENT)])
        else:
            add(move(park[p], r) for p, q in targets.items() if q == r)
    else:
        # All endpoints strict. Private children coexist with all declared
        # endpoints. Probe every root but b, then switch parking to a.
        a, b = plan.roots[:2]
        one, two = _parking(plan, b), _parking(plan, a)
        x = {p: next(one) for p in targets}
        y = {p: next(two) for p in targets}
        first.extend(move(p, x[p]) for p in targets)
        add(first)
        add(delete(p, scratch) for p in optional)
        probe([q for q in plan.roots if q != b])
        add(move(x[p], y[p]) for p in targets)
        probe([b])
        last = [move(y[p], q) for p, q in targets.items()]
        last.extend(put(q, v, Guard.ABSENT) for q, v in constants.items())
        add(last)
    if len(layers) > 7+bool(optional) or not all(map(independent, layers)):
        raise AssertionError("invalid layering")
    if compile_edits(a for row in layers for a in row) != plan:
        raise AssertionError("non-equivalent schedule")
    return Schedule(sum(map(len, layers)), tuple(layers))


def limit(schedule, lanes):
    """Split each round in order into independent batches."""
    if lanes < 1:
        raise ValueError("expected positive lanes")
    layers = tuple(row[i:i+lanes] for row in schedule.layers
                   for i in range(0, len(row), lanes))
    return Schedule(schedule.work, layers)
