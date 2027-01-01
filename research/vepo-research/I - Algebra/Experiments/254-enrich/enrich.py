"""Label-support inclusion for strengthening static finish-time lower bounds."""
from progress import _bits
from synclabel import forbidden


def compatible(parents, masks):
    jobs = list(masks)
    ids = {e: i for i, e in enumerate(jobs)}
    adj = [((1 << len(jobs))-1) ^ (1 << i) for i in range(len(jobs))]
    for e, f in forbidden(parents, masks)[0]:
        adj[ids[e]] &= ~(1 << ids[f])
        adj[ids[f]] &= ~(1 << ids[e])
    return jobs, adj


def encode(jobs, sets):
    labels = dict.fromkeys(jobs, 0)
    for i, s in enumerate(sorted(set(sets))):
        for j in _bits(s):
            labels[jobs[j]] |= 1 << i
    return labels


def maximal(adj, *, limit=1000, calls=50000):
    """Pivoted Bron-Kerbosch. Raise rather than emit a partial basis."""
    answer = []

    def visit(chosen, p, x):
        nonlocal calls
        calls -= 1
        if calls < 0:
            raise OverflowError("calls")
        if not p | x:
            if chosen:
                answer.append(chosen)
                if len(answer) > limit:
                    raise OverflowError("cliques")
            return
        pivot = max(_bits(p | x), key=lambda j: (p & adj[j]).bit_count())
        for i in _bits(p & ~adj[pivot]):
            visit(chosen | (1 << i), p & adj[i], x & adj[i])
            p ^= 1 << i
            x |= 1 << i

    visit(0, (1 << len(adj))-1, 0)
    return answer


def extend(jobs, adj, labels):
    """Enlarge existing compatible supports greedily, preserving all old overlaps."""
    supports = {}
    for i, e in enumerate(jobs):
        for k in _bits(labels[e]):
            supports[k] = supports.get(k, 0) | 1 << i
    enlarged = []
    for s in supports.values():
        options = (1 << len(jobs))-1
        for i in _bits(s):
            if s & ~(adj[i] | (1 << i)):
                raise ValueError("incompatible jobs")
            options &= adj[i]
        while options:
            bit = options & -options
            s |= bit
            options &= adj[bit.bit_length()-1]
        enlarged.append(s)
    return encode(jobs, enlarged)
