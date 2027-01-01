"""Use path cuts of high-scoring writers to certify target start bounds."""
from progress import _bits


def expand(parents, read, bad):
    """All relevant producers compatible with every assigned reader."""
    allowed = dict.fromkeys(read, 0)
    past = {-1: set()}
    for j, row in enumerate(parents):
        past[j] = set()
        for i in row:
            b = i, j
            past[j].update(past[i])
            past[j].add(b)
            for a in past[i]:
                allowed[a] |= read[b]
    for a, b in bad:
        allowed[a] &= ~read[b]
    return allowed


def cuts(parents, weights, starts, write, read, *, limit=2000000):
    """Per reader, report channels cutting all prefixes at the required threshold."""
    data = {-1: {}}
    good = {}
    steps = 0
    for j, row in enumerate(parents):
        for i in row:
            if i not in data:
                continue
            a = i, j
            t = starts[a]
            good[a] = sum(1 << c for c in _bits(read[a]) if data[i].get(c, 0) >= t)
            out = data[i].copy()
            score = t+weights[a]
            for c in _bits(write[a]):
                out[c] = max(out.get(c, 0), score)
            steps += len(out)+read[a].bit_count()
            if steps > limit:
                raise OverflowError("cut entries")
            if j in data:
                prior = data[j]
                out = {c:min(prior[c], out[c]) for c in out.keys() & prior.keys()}
            data[j] = out
    return {e:c for e,c in good.items() if starts[e]}, steps


def layered(k):
    """k channels for order and 2^k-1 for the strongest starts."""
    if not 1 <= k <= 10:
        raise ValueError("family size")
    ps, masks, weights = [], {}, {}
    producers, readers = {}, {}

    def job(entries):
        j = len(ps)
        ps.append([])
        for i, m, w in entries:
            ps[j].append(i)
            masks[i, j] = m
            weights[i, j] = w
        return j

    sets = range(1, 1 << k)
    ends = []
    for s in sets:
        i = -1
        for r in range(k):
            x = sum(1 << ((t-1)*k+r) for t in sets if t >> r & 1)
            j = job([(i, x, s.bit_count() if s >> r & 1 else k)])
            producers[s, r] = i, j
            i = j
        ends.append((i, 0, 0))
    i = job(ends)
    for t in sets:
        j = job([(i, t << ((t-1)*k), 1)])
        readers[t] = i, j
        i = j
    return ps, masks, weights, producers, readers
