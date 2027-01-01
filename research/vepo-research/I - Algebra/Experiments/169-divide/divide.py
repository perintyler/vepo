"""Divisibility and canonical witnesses in the guarded transaction monoid."""
from guards import Guard, Leaf, Original, Plan, Region, compose, prefixes
from realize import possible

FILL = Leaf(0o100644, b'representative')


def _require(*args):
    if any(p is None or not possible(p) for p in args):
        raise ValueError("expected nonzero executable plans")


def rank(p):
    return sum(isinstance(v, Original) for _, v in p.outputs)


def section(p, fill=FILL):
    """Choose a representative preimage of every successful result."""
    _require(p)
    inputs, back = [], {}
    for path, value in p.outputs:
        if isinstance(value, Original):
            inputs.append((path, Guard.PRESENT))
            back[value.path] = Original(path)
        else:
            inputs.append((path, value))
    outputs = tuple((path, back.get(path, fill) if test is Guard.PRESENT else test)
                    for path, test in p.inputs if test is not Guard.ANY)
    return Plan(p.roots, tuple(inputs), outputs)


def finish(p, target):
    """Solve p then X = target. None means no such factor."""
    _require(p, target)
    x = compose(section(p), target)
    return x if compose(p, x) == target else None


def prepare(p, target):
    """Solve X then p = target."""
    _require(p, target)
    x = compose(target, section(p))
    return x if compose(x, p) == target else None


def right_class(p):
    return p.roots, p.inputs, frozenset(v.path for _, v in p.outputs if isinstance(v, Original))


def left_class(p):
    return p.roots, tuple((q, Guard.PRESENT if isinstance(v, Original) else v)
                          for q, v in p.outputs)

def sandwich(p, target, fill=FILL):
    """Solve X then p then Y = target. Supports arbitrary strict root extensions."""
    _require(p, target)
    roots = set(target.roots)
    if any(q not in roots and roots.isdisjoint(prefixes(q)) for q in p.roots):
        return None
    outputs = [(q, t if isinstance(t, Leaf) else fill) for q, t in p.outputs]
    variables = [v for _, v in target.outputs if isinstance(v, Original)]
    if p.roots == target.roots:
        if len(variables) > rank(p):
            return None
        for i, (q, v) in enumerate(p.outputs):
            if variables and isinstance(v, Original):
                outputs[i] = (q, variables.pop())
    elif variables:
        covered = set(p.roots)
        r = next(q for q in target.roots if q not in covered)
        region = Region(p.roots)
        i = 0
        while variables:
            q = r+b'/'+str(i).encode()
            i += 1
            if q not in region:
                outputs.append((q, variables.pop()))
    bridge = Plan(target.roots, target.inputs, tuple(sorted(outputs)))
    before = prepare(p, bridge)
    after = finish(bridge, target)
    if before is None or after is None or compose(compose(before, p), after) != target:
        raise AssertionError("factorization failed")
    return before, after
