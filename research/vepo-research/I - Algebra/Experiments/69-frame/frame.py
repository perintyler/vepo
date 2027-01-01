"""Exact minimum framed cost for concatenated independent binary edit menus."""

from collections import Counter

from binary_normal import normalize_binary


def _layout(form):
    tape = []
    cores = []
    positions = [0]
    for menu in form:
        if len(menu) == 1:
            tape.extend(next(iter(menu)))
        else:
            cores.append(tuple(menu))
            positions.append(len(tape))
    positions.append(len(tape))
    return tape, cores, positions


def _windows(form, work):
    tape, cores, hi = _layout(form)
    rev = ((w[::-1] for w in g) for g in reversed(form))
    _, _, backward = _layout(normalize_binary(rev, work=work))
    lo = [len(tape) - i for i in reversed(backward)]
    return tape, cores, lo, hi


def _place(lo, hi, units, header, work):
    # Indices include the fixed left and right endpoints.
    dp = [-header]
    parent = []
    first = 0
    best = None
    for end, point in enumerate(lo):
        work['items'] += 1
        x = units[point]
        while units[hi[first]] < x:
            work['expired'] += 1
            candidate = dp[first] - units[hi[first]], first
            if best is None or candidate < best:
                best = candidate
            first += 1
        value, start = dp[first], first
        if best is not None and best[0] + x < value:
            value, start = best[0] + x, best[1]
        dp.append(value + header)
        parent.append(start)

    result = [0] * len(lo)
    end = len(lo) - 1
    while end >= 0:
        start = parent[end]
        base = min(hi[start], lo[end])
        for i in range(start, end + 1):
            result[i] = max(base, lo[i])
        end = start - 1
    return result


def _move(menu, shift):
    if not shift:
        return menu
    word = next(w for w in menu if w)
    k = (-shift) % len(word)
    return (), word[k:] + word[:k]


def frame_binary(stages, header, *, token_cost=None, work=None):
    """Return an equivalent plan minimizing stored token costs plus menu headers.

    header is the positive integer overhead per singleton menu. Any fixed
    overhead per binary menu is immaterial since their number is invariant.
    token_cost(token) defaults to one and must give positive integers.
    The input conventions and count observer are those of normalize_binary.
    """
    if type(header) is not int or header < 1:
        raise ValueError('expected positive singleton overhead')
    if work is None:
        work = Counter()
    normal = normalize_binary(stages, work=work)
    doubles = normal.count(((), ()))
    tape, cores, lo, hi = _windows(normal[doubles:], work)
    units = [0]
    for token in tape:
        cost = 1 if token_cost is None else token_cost(token)
        if type(cost) is not int or cost < 1:
            raise ValueError('expected positive integer token cost')
        units.append(units[-1] + cost)
    result = [((), ())] * doubles
    if not cores:
        if tape:
            word = tuple(tape)
            if doubles and units[-1] <= header:
                result[-1] = word, word
            else:
                result.append((word,))
        return tuple(result)

    positions = _place(lo, hi, units, header, work)
    previous = 0
    for i, core in enumerate(cores, 1):
        p = positions[i]
        pair = _move(core, hi[i] - p)
        if previous < p:
            chunk = tuple(tape[previous:p])
            if units[p] - units[previous] <= header:
                pair = tuple(chunk + w for w in pair)
            else:
                result.append((chunk,))
        result.append(pair)
        previous = p
    if previous < len(tape):
        chunk = tuple(tape[previous:])
        if units[-1] - units[previous] <= header:
            result[-1] = tuple(w + chunk for w in result[-1])
        else:
            result.append((chunk,))
    return tuple(result)
