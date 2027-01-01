"""Static directed channels for route precedence and abstract finish bounds."""
from progress import _bits
from routecover import covers
from synclabel import forbidden


def graph(pairs, bad):
    source, target = {}, {}
    for i, (a, b) in enumerate(pairs):
        source[a] = source.get(a, 0) | 1 << i
        target[b] = target.get(b, 0) | 1 << i
    left, right = dict.fromkeys(source, 0), dict.fromkeys(target, 0)
    for a, b in bad:
        if a in source and b in target:
            left[a] |= target[b]
            right[b] |= source[a]
    return [left[a] | right[b] for a, b in pairs]


def assign(jobs, pairs, colors):
    write, read = dict.fromkeys(jobs, 0), dict.fromkeys(jobs, 0)
    for (a, b), color in zip(pairs, colors, strict=True):
        write[a] |= color
        read[b] |= color
    return write, read


def verify(pairs, bad, write, read):
    return (all(write[a] & read[b] for a, b in pairs) and
            not any(write[a] & read[b] for a, b in bad))


def strongest(parents, masks):
    """One register per reader. Remove producers that cannot occur before it."""
    bad = forbidden(parents, masks)[0]
    past = {-1: set()}
    write = dict.fromkeys(masks, 0)
    read = {e: 1 << k for k, e in enumerate(masks)}
    for j, row in enumerate(parents):
        past[j] = set()
        for i in row:
            b = i, j
            past[j].add(b)
            past[j].update(past[i])
            for a in past[i]:
                if (a, b) not in bad:
                    write[a] |= read[b]
    return write, read


def abstract(parents, weights, write, read, *, limit=5000000):
    """Return job start lower bounds, terminal height lower bound, coordinate accesses."""
    rows = {-1: ({}, 0)}
    starts = {}
    accesses = 0
    for j, row in enumerate(parents):
        for i in row:
            if i not in rows:
                continue
            e = i, j
            if weights[e] < 0 or read[e] < 0 or write[e] < 0:
                raise ValueError("negative input")
            clock, height = rows[i]
            accesses += read[e].bit_count()+write[e].bit_count()
            if accesses > limit:
                raise OverflowError("coordinate accesses")
            t = max((clock.get(c, 0) for c in _bits(read[e])), default=0)
            starts[e] = t
            end = t+weights[e]
            out = clock.copy()
            for c in _bits(write[e]):
                out[c] = max(out.get(c, 0), end)
            h = max(height, end)
            if j in rows:
                prior, bound = rows[j]
                out = {c:min(out[c], prior[c]) for c in prior.keys() & out.keys()}
                h = min(h, bound)
            rows[j] = out, h
    return starts, rows[len(parents)-1][1], accesses
