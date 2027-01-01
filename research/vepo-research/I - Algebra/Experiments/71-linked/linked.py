"""Exact comparison for concatenated word choices controlled by shared bits."""

from collections import Counter


def _read(plan, names, codes):
    stages = []
    for stage in plan:
        args = tuple(stage)
        if len(args) == 1:
            x = y = tuple(args[0])
            name = 0
        elif len(args) == 3:
            name = names.setdefault(args[0], len(names) + 1)
            x, y = map(tuple, args[1:])
        else:
            raise ValueError('expected (word,) or (name, zero_word, one_word)')
        for w in (x, y):
            for t in w:
                codes.setdefault(t, len(codes) + 1)
        stages.append((name, x, y))
    return stages


def _encode(plan, codes, bits):
    def value(w):
        v = 0
        for t in reversed(w):
            v = (v << bits) + codes[t]
        return v

    return [(i, (value(a), value(b)), (bits * len(a), bits * len(b)))
            for i, a, b in plan if a or b]


def _row(anchor, plans, weights, work):
    # One separable term times the whole difference, summed over assignments.
    # Each sweep changes a single coordinate of the running product.
    values = []
    for plan in plans:
        left = anchor.copy()
        factors = [a * u + b * v for (a, b), (u, v) in zip(left, weights)]
        total = 1
        for factor in factors:
            total *= factor
        if not total:
            return 0
        acc = 0
        for i, (x, y), (p, q) in plan:
            work['terms'] += 1
            rest = total // factors[i]
            a, b = left[i]
            u, v = weights[i]
            acc += rest * (a * u * x + b * v * y)
            a, b = a << p, b << q
            left[i] = a, b
            factors[i] = a * u + b * v
            total = rest * factors[i]
        values.append(acc)
    work['rows'] += 1
    return values[0] - values[1]


def _anchors(plans, size):
    for plan in plans:
        offsets = [(1, 1)] * size
        for i, (x, y), (p, q) in plan:
            a, b = offsets[i]
            offsets[i] = a * x, b * y
            yield offsets
            offsets[i] = a << p, b << q


def linked_difference(first, second, *, nearest=False, work=None):
    """Return a distinguishing bit dictionary, or None for exact equality.

    A stage is (word,) or (name, zero_word, one_word). Repeated names
    share the same bit, including across both plans. Tokens and names are
    hashable. nearest=True minimizes the number of ones, using larger
    integers. The empty dictionary is a possible witness.
    """
    if work is None:
        work = Counter()
    names, codes = {}, {}
    raw = [_read(plan, names, codes) for plan in (first, second)]
    bits = max(1, len(codes).bit_length())
    plans = [_encode(plan, codes, bits) for plan in raw]
    n = len(names)
    length = max(sum(max(p, q) for _, _, (p, q) in plan) for plan in plans)
    width = n + 2 * length + 2
    weights = [(1, 0)] + [(1, (1 << width) if nearest else 1)] * n
    best = None
    for term in _anchors(plans, n + 1):
        value = _row(term, plans, weights, work)
        if not value:
            continue
        degree = ((value & -value).bit_length() - 1) // width if nearest else 0
        if best is None or degree < best:
            anchor = term.copy()
            best = degree
        if best == 0:
            break
    if best is None:
        return None

    result = {}
    for name, i in names.items():
        old = weights[i]
        weights[i] = (1, 0)
        value = _row(anchor, plans, weights, work)
        if nearest:
            value %= 1 << ((best + 1) * width)
        if value:
            result[name] = 0
        else:
            weights[i] = (0, old[1])
            result[name] = 1
    return result
