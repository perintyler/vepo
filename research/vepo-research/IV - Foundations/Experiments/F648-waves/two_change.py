"""Fixed disjoint comparison waves for up to two changes per label."""

from dataclasses import dataclass
from itertools import combinations

from change_point import _validate


@dataclass(frozen=True)
class Recovery:
    gap_masks: tuple[int, ...]
    discrepancies: tuple[tuple[str, str], ...]


_ANCHORS = (
    ((2, 5), (4, 6), (3, 7)),
    ((0, 6), (1, 7), (2, 4), (3, 5)),
    ((0, 2), (3, 6), (1, 4), (5, 7)),
    ((2, 6), (1, 3), (4, 7), (0, 5)),
)

_BLOCKS = {
    6: (
        ((1, 4), (3, 5)),
        ((0, 3), (1, 5), (2, 4)),
        ((0, 4), (1, 3), (2, 5)),
        ((0, 5), (1, 2), (3, 4)),
    ),
    7: tuple(tuple((i, 3 + (i + j) % 4) for i in range(3)) for j in range(4)),
    8: tuple(tuple((i, 4 + (i + j) % 4) for i in range(4)) for j in (1, 2, 3))
       + (((4, 5), (6, 7)),),
}


def _split(n):
    if n < 8:
        raise ValueError("need at least eight snapshots")
    choices = []
    for six in range(7):
        for eight in range(7):
            rest = n - 8 - 6 * six - 8 * eight
            if rest >= 0:
                seven, direct = divmod(rest, 7)
                count = 15 + 11 * six + 12 * seven + 14 * eight + 3 * direct
                choices.append((direct, count, six, seven, eight))
    return min(choices)


def _indices(n):
    direct, _, six, seven, eight = _split(n)
    blocks = [[] for _ in range(six + seven + eight)]
    sizes = [6] * six + [7] * seven + [8] * eight
    anchors = []
    i = eight
    for gap in range(8):
        anchors.append(i)
        i += 1
        for group, size in zip(blocks, sizes):
            if gap < min(7, size):
                group.append(i)
                i += 1
    # The eighth local position precedes the first anchor.
    for j in range(eight):
        blocks[six + seven + j].append(j)
    return anchors, blocks, range(n - direct, n)


def _pair(a, b):
    return min(a, b), max(a, b)


def _waves(anchors, blocks, tail):
    waves = [[] for _ in range(4)]
    for vertices, pattern in [(anchors, _ANCHORS)] + [(v, _BLOCKS[len(v)]) for v in blocks]:
        for wave, edges in zip(waves, pattern):
            wave.extend(_pair(vertices[a], vertices[b]) for a, b in edges)
    if tail:
        for shift in range(3):
            waves.append([(anchors[(j + shift) % 8], v) for j, v in enumerate(tail)])
    return waves


def schedule(history, *, max_pairs):
    """Each inner tuple can be read concurrently without sharing endpoints."""
    _validate(history, ())
    if type(max_pairs) is not int or max_pairs < _split(len(history))[1]:
        raise ValueError("comparison allowance exceeded")
    return tuple(tuple((history[a], history[b]) for a, b in wave)
                 for wave in _waves(*_indices(len(history))))


def _fit(vertices, pattern, table, candidates, full):
    # Each label independently tolerates at most one bad incident answer.
    edges = [(i, j, table[_pair(vertices[i], vertices[j])])
             for wave in pattern for i, j in wave]
    values = [0] * len(vertices)
    found = 0
    for option, allowed in candidates:
        if not allowed:
            continue
        seen = [0] * len(vertices)
        for i, j, x in edges:
            wrong = x ^ option[i] ^ option[j]
            allowed &= ~(wrong & (seen[i] | seen[j]))
            seen[i] |= wrong
            seen[j] |= wrong
        if allowed & found:
            return None
        found |= allowed
        for i, value in enumerate(option):
            values[i] |= value & allowed
    return values if found == full else None


def _anchor_options(full):
    for size in range(3):
        for cuts in combinations(range(1, 8), size):
            x = 0
            option = []
            for i in range(8):
                if i in cuts:
                    x ^= full
                option.append(x)
            yield option, full


def _options(width, base, full):
    # Insert i uses its left anchor as reference, except the exterior insert.
    ref = base[:min(width, 7)] + ([base[0]] if width == 8 else [])
    changes = [x ^ y for x, y in zip(base, base[1:])]
    once = twice = 0
    for x in changes:
        twice |= once & x
        once |= x
    yield ref, full
    for i in range(width):
        allowed = full ^ twice if i == 7 else changes[i] | (full ^ once)
        option = ref.copy()
        option[i] ^= full
        yield option, allowed
        for j in range(i + 1, width):
            allowed = changes[i] & ((full ^ twice) if j == 7 else changes[j])
            both = option.copy()
            both[j] ^= full
            yield both, allowed


def decode(history, replies, *, labels, max_work):
    """Return changes and observed mismatches, or None when no model fits."""
    _validate(history, ())
    n = len(history)
    _, _, six, seven, eight = _split(n)
    if type(labels) is not int or labels < 1:
        raise ValueError("expected a positive integer label count")
    work = (640 * (1 + six + seven + eight) + 32 * n) * ((labels + 63) // 64)
    if type(max_work) is not int or max_work < work:
        raise ValueError("mask allowance exceeded")
    anchors, blocks, tail = _indices(n)
    waves = _waves(anchors, blocks, tail)
    if (type(replies) is not tuple or len(replies) != len(waves)
            or any(type(xs) is not tuple or len(xs) != len(wave)
                   or any(type(x) is not int or x < 0 or x.bit_length() > labels for x in xs)
                   for wave, xs in zip(waves, replies))):
        raise ValueError("expected one in-range mask per scheduled pair")
    table = {edge: x for wave, xs in zip(waves, replies) for edge, x in zip(wave, xs)}
    full = (1 << labels) - 1
    base = _fit(anchors, _ANCHORS, table, _anchor_options(full), full)
    if base is None:
        return None
    values = [0] * n
    for i, x in zip(anchors, base):
        values[i] = x
    for vertices in blocks:
        width = len(vertices)
        result = _fit(vertices, _BLOCKS[width], table, _options(width, base, full), full)
        if result is None:
            return None
        for i, x in zip(vertices, result):
            values[i] = x
    for j, v in enumerate(tail):
        a, b, c = (values[u] ^ table[u, v] for u in
                   (anchors[(j + offset) % 8] for offset in range(3)))
        values[v] = (a & b) | (b & c) | (c & a)
    # Locally legal interleavings or bits can jointly violate either limit.
    gaps = tuple(x ^ y for x, y in zip(values, values[1:]))
    once = twice = 0
    for mask in gaps:
        if twice & mask:
            return None
        twice |= once & mask
        once |= mask
    used = set()
    bad = []
    for (i, j), x in table.items():
        if x != values[i] ^ values[j]:
            if i in used or j in used:
                return None
            used.update((i, j))
            bad.append((history[i], history[j]))
    return Recovery(gaps, tuple(bad))
