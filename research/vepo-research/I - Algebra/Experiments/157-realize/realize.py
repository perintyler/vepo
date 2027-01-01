"""Image and a linear edit bound for guards.compile_edits (Python 3.13)."""
from guards import (Guard, Leaf, Original, Plan, _roots, _valid, compile_edits,
                    delete, move, prefixes, put)


def validate(plan: Plan):
    """Validate the wider canonical syntax, including unrealizable plans."""
    roots = set(plan.roots)
    sources = dict(plan.inputs)
    seen = set()
    for paths in (plan.roots, *(tuple(p for p, _ in row)
                                for row in (plan.inputs, plan.outputs))):
        for p in paths:
            _valid(p)
            if p not in roots and roots.isdisjoint(prefixes(p)):
                raise ValueError("outside roots")
        if _roots(paths) != paths:
            raise ValueError("expected sorted antichain")
    for _, v in plan.inputs:
        if not isinstance(v, Leaf) and v is not Guard.ANY and v is not Guard.PRESENT:
            raise ValueError("invalid input")
    for _, v in plan.outputs:
        if isinstance(v, Leaf):
            continue
        if (not isinstance(v, Original) or sources.get(v.path) is not Guard.PRESENT
                or v.path in seen):
            raise ValueError("expected a linear required source")
        seen.add(v.path)
    return seen


def possible(plan: Plan) -> bool:
    live = validate(plan)
    return len(plan.roots) != 1 or len(live) <= 1


def _parking(plan, root):
    used = {p[len(root)+1:].split(b'/', 1)[0] for p, _ in plan.inputs + plan.outputs
            if p.startswith(root + b'/')}
    i = 0
    while True:
        name = str(i).encode()
        if name not in used:
            yield root + b'/' + name
        i += 1


def realize(plan: Plan) -> tuple[Plan, ...] | None:
    """Return primitive atoms or None for impossible nonzero specifications."""
    live = validate(plan)
    if len(plan.roots) == 1 and len(live) > 1:
        return None
    word = []
    temp = Leaf(0o100644, b'temporary')

    def clear(p, test):
        if test in (Guard.ANY, Guard.ABSENT):
            word.append(put(p, temp, test))
            test = temp
        word.append(delete(p, test))

    for p, test in plan.inputs:
        if p not in live:
            clear(p, test)
    targets = {v.path: p for p, v in plan.outputs if isinstance(v, Original)}
    if not live:
        for r in plan.roots:
            clear(r, Guard.ABSENT)
    elif len(plan.roots) == 1:
        r, = plan.roots
        s, = live
        t = targets[s]
        if s == r == t:
            x = next(_parking(plan, r))
            word.extend((move(s, x), move(x, t)))
        else:
            if s != r:
                word.append(move(s, r))
            if t != r:
                word.append(move(r, t))
    else:
        a, b = plan.roots[:2]
        first, second = _parking(plan, a), _parking(plan, b)
        # Evacuate any leaf at a itself before using a as storage.
        one = {s: next(first) for s in sorted(live, key=lambda s: (s != a, s))}
        word.extend(move(s, x) for s, x in one.items())
        for r in plan.roots[1:]:
            clear(r, Guard.ABSENT)
        two = {s: next(second) for s in one}
        word.extend(move(x, two[s]) for s, x in one.items())
        clear(a, Guard.ABSENT)
        for s in sorted(two, key=lambda s: targets[s] == b):
            word.append(move(two[s], targets[s]))
    word.extend(put(p, v, Guard.ABSENT) for p, v in plan.outputs if isinstance(v, Leaf))
    if compile_edits(word) != plan:
        raise AssertionError("failed realization")
    return tuple(word)
