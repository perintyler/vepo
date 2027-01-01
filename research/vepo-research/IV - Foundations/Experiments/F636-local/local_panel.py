"""Minimum comparison panels for one change per label and local errors."""

from dataclasses import dataclass

from change_point import _validate


@dataclass(frozen=True)
class Recovery:
    gap_masks: tuple[int, ...]
    discrepancies: tuple[tuple[str, str], ...]


def count(history, degree):
    """Minimum number of fixed comparisons for positive local error budget."""
    _validate(history, ())
    n = len(history)
    if type(degree) is not int or degree < 1 or n < 4 * degree + 1:
        raise ValueError("require positive degree and at least 4*degree+1 snapshots")
    base = ((n - 1) * (2 * degree + 1) + 1) // 2
    if n == 4 * degree + 1:
        return base + degree
    return base + int(n == 4 * degree + 2)


def _cycle(n, start):
    for distance in range(start, n // 2 + 1):
        for i in range(n // 2 if distance * 2 == n else n):
            j = (i + distance) % n
            yield min(i, j), max(i, j)


def _step(n, stride):
    for i in range(0, n, 2):
        a, b = i * stride % n, (i + 1) * stride % n
        yield min(a, b), max(a, b)


def _panel(n, degree):
    active = n - 1
    half = active // 2
    if active == 4 * degree:
        yield from _cycle(active, degree)
        for i in range(degree + 1, 3 * degree, 2):
            yield i, active
    elif active == 4 * degree + 1:
        yield from _cycle(active, degree + 1)
        yield from _step(active, degree)
        yield 2 * degree, active
    else:
        omit = set()
        if active % 2:
            omit = set(list(_step(active, half))[:-1])
        for pair in _cycle(active, half - degree):
            if pair not in omit:
                yield pair


def request(history, *, degree, max_pairs):
    size = count(history, degree)
    if type(max_pairs) is not int or max_pairs < size:
        raise ValueError("comparison allowance exceeded")
    return tuple((history[a], history[b]) for a, b in _panel(len(history), degree))


def _add(a, b, width):
    # Signed two's-complement bit planes, least significant first.
    carry = 0
    out = []
    for i in range(width):
        x = a[min(i, len(a) - 1)]
        y = b[min(i, len(b) - 1)]
        xy = x ^ y
        out.append(xy ^ carry)
        carry = (x & y) | (xy & carry)
    return out


def _clip(a, width, full):
    # Saturate to the signed range of width bits.
    sign = a[-1]
    overflow = 0
    for plane in a[width - 1:-1]:
        overflow |= plane ^ sign
    low = overflow & (full ^ sign)
    keep = full ^ overflow
    return [(x & keep) | low for x in a[:width - 1]] + [sign]


def _positive(events, full):
    """Strictly positive prefix sums of masked unit changes in each lane."""
    if not events:
        return []
    height = (len(events) - 1).bit_length()
    rows = [[[pos | neg, neg] for pos, neg in events]]
    rows[0].extend([[0, 0]] * ((1 << height) - len(events)))
    for level in range(1, height + 1):
        old = rows[-1]
        rows.append([_add(old[i], old[i + 1], level + 2)
                     for i in range(0, len(old), 2)])
    # At length L the signed range [-4L, 4L-1] keeps every reachable sign.
    offsets = [[0] * (height + 3)]
    for level in range(height, 0, -1):
        children = []
        for i, offset in enumerate(offsets):
            children.append(_clip(offset, level + 2, full))
            right = _add(offset, rows[level - 1][2 * i], level + 4)
            children.append(_clip(right, level + 2, full))
        offsets = children
    result = []
    for p, u in zip(offsets, rows[0]):
        a, b, c, sign = _add(p, u, 4)
        result.append((a | b | c) & (full ^ sign))
    return result[:len(events)]


def _violations(row, base, degree, full):
    # Start with all predictions equal to base, then invert neighbors
    # one at a time as they move to the left side of the proposed gap.
    masks = [x ^ base for _, x in row]
    events = [(x, 0) for x in masks] + [(0, full)] * degree
    events.extend((full ^ x, x) for x in masks)
    return _positive(events, full)[len(row) + degree - 1:]


def _candidates(n, incident, degree, full):
    steps = [[] for _ in range(n + 1)]
    for v, row in enumerate(incident):
        if len(row) <= degree:
            continue
        sides = [_violations(row, base, degree, full) for base in (0, full)]
        # Each neighbor and v itself introduces at most one new boundary.
        cuts = sorted({1, n, v + 1} | {u + 1 for u, _ in row})
        j = 0
        for left, right in zip(cuts, cuts[1:]):
            while j < len(row) and row[j][0] < left:
                j += 1
            bad = sides[int(left > v)][j]
            steps[left].append((bad, 0))
            steps[right].append((0, bad))
    events = []
    positions = []
    for gap in range(1, n):
        events.extend(steps[gap])
        positions.append(len(events))
    blocked = [0] + _positive(events, full)
    return tuple(full ^ blocked[i] for i in positions)


def decode(history, answers, *, degree, labels, max_work):
    """Return the unique clean gaps and incorrect pairs, or None if impossible."""
    size = count(history, degree)
    n = len(history)
    if type(labels) is not int or labels < 1:
        raise ValueError("expected positive label count")
    if type(max_work) is not int or max_work < 32 * (n + size) * ((labels + 63) // 64):
        raise ValueError("mask allowance exceeded")
    if (type(answers) is not tuple or len(answers) != size
            or any(type(x) is not int or x < 0 or x.bit_length() > labels for x in answers)):
        raise ValueError("expected one in-range mask per requested pair")
    full = (1 << labels) - 1
    edges = tuple(_panel(n, degree))
    incident = [[] for _ in history]
    for (a, b), x in zip(edges, answers, strict=True):
        incident[a].append((b, x))
        incident[b].append((a, x))
    for row in incident:
        row.sort()
    gaps = _candidates(n, incident, degree, full)
    values = [0]
    for x in gaps:
        if values[-1] & x:
            return None
        values.append(values[-1] | x)
    if values[-1] != full:
        return None
    # Different labels can each fit separately yet jointly exceed the budget.
    bad = []
    load = [0] * n
    for (a, b), x in zip(edges, answers):
        if x != values[a] ^ values[b]:
            load[a] += 1
            load[b] += 1
            if max(load[a], load[b]) > degree:
                return None
            bad.append((history[a], history[b]))
    return Recovery(gaps, tuple(bad))
