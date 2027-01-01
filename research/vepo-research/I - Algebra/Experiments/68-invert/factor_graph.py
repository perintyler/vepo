"""Exact binary product recognition with unrestricted overlaps and path counts."""

from collections import Counter

from binary_normal import normalize_binary
from trace_verify import _dot, _minus, index_paths


def _longest(index, final):
    """Choose a single maximizing path in the positive input graph."""
    dist = [-1] * index.n
    prev = [None] * index.n
    for i in index.start:
        dist[i] = 0
    for i, row in enumerate(index.out):
        if dist[i] >= 0:
            for x, edges in row.items():
                for j, _ in edges:
                    if dist[j] < dist[i] + 1:
                        dist[j] = dist[i] + 1
                        prev[j] = (i, x)
    i = max(final, key=dist.__getitem__)
    result = []
    while prev[i] is not None:
        i, x = prev[i]
        result.append(x)
    return tuple(reversed(result))


def _gaps(index, final, length, scale):
    """The length polynomial must be a monomial times powers of two and binomials."""
    v = index.start
    profile = []
    for _ in range(length + 1):
        profile.append(_dot(v, final))
        nxt = Counter()
        for i, count in v.items():
            for edges in index.out[i].values():
                index.work['hist_edges'] += len(edges)
                for j, w in edges:
                    nxt[j] += count * w
        v = nxt
    low = next(i for i, v in enumerate(profile) if v)
    unit = profile[low]
    if unit < scale or unit & (unit - 1) or any(x % unit for x in profile):
        return None
    row = [x // unit for x in profile[low:]]
    gaps = Counter({0: unit.bit_length() - scale.bit_length()})
    for d in range(1, len(row)):
        while row[d]:
            for j in range(d, len(row)):
                row[j] -= row[j - d]
                if row[j] < 0:
                    return None
            if any(row[-d:]):
                return None
            index.work['hist_subtractions'] += len(row) - d
            gaps[d] += 1
    return gaps


def _endings(index, f):
    """Mass by last token. This is for guessing, never the equality proof."""
    counts = Counter()
    for i, v in f.items():
        for x, edges in index.back[i].items():
            index.work['end_edges'] += len(edges)
            counts[x] += v * sum(index.mass.get(j, 0) * w for j, w in edges)
    return [x for x, v in counts.items() if v]


def _stem(index, f, x, limit):
    tokens = [x]
    for _ in range(limit - 1):
        f = index.pull(f, [tokens[-1]])
        if _dot(f, index.start):
            break
        labels = _endings(index, f)
        if len(labels) != 1:
            break
        tokens.append(labels[0])
    return tuple(reversed(tokens))


def _norm(index, f):
    return _dot(f, index.project(f))


def _remove(index, f, longest, stop, gaps):
    labels = _endings(index, f)
    empty = _dot(index.start, f)
    if not empty and len(labels) == 1:
        x = labels[0]
        if x != longest[stop - 1]:
            return None
        part = index.pull(f, (x,))
        if _norm(index, f) != _norm(index, part):
            return None
        return ((x,),), part, 1

    projection = None
    for length in sorted(gaps, reverse=True):
        if length == 0 or not gaps[length] or length > stop:
            continue
        if projection is None:
            projection = index.project(f)
        word = longest[stop - length:stop]
        index.work['optional_probes'] += 1
        g = index.repeat(f, word, -1)
        if 2 * _dot(g, projection) == _dot(f, projection):
            gaps[length] -= 1
            return ((), word), _minus(f, g), length

    if empty or len(labels) != 2:
        return None
    a, b = (_stem(index, f, x, stop) for x in labels)
    i = 0
    while i < min(len(a), len(b)) and a[i] == b[i]:
        i += 1
    a, b = a[i:], b[i:]
    gap = abs(len(a) - len(b))
    if not a or not b or not gaps[gap]:
        return None
    width = max(len(a), len(b))
    if longest[stop - width:stop] not in (a, b):
        return None
    left, right = index.pull(f, a), index.pull(f, b)
    if _norm(index, _minus(left, right)) or _norm(index, f) != 2 * _norm(index, left):
        return None
    gaps[gap] -= 1
    return (a, b), left, width


def factor_binary(graph, start, final, *, work=None, max_pairs=1_000_000, max_steps=5_000_000):
    """Return canonical exact binary menus for a nonempty graph or None.

    Accepts the graph format and synchronized index limits of index_paths.
    Counts all paths with multiplicity. No prefix or suffix code is required.
    The limits cover index construction only.
    """
    if work is None:
        work = Counter()
    source = index_paths(graph, start, final, work=work, max_pairs=max_pairs, max_steps=max_steps)
    index, f = source._index, source._final
    if source.mass & (source.mass - 1):
        return None
    longest = _longest(index, f)
    stop = len(longest)
    scale = source.count(longest)
    if scale & (scale - 1):
        return None
    gaps = _gaps(index, f, stop, scale)
    if gaps is None:
        return None
    stages = []
    while stop:
        trial = _remove(index, f, longest, stop, gaps)
        if trial is None:
            return None
        stage, f, width = trial
        stages.append(stage)
        stop -= width
        work['removed'] += 1
    if (any(gaps.values()) or _dot(index.start, f) != scale
            or _norm(index, f) != scale * scale):
        return None
    stages.extend([((), ())] * (scale.bit_length() - 1))
    return normalize_binary(reversed(stages))
