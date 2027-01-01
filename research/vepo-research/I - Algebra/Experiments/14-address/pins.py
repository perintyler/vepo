"""Minimum cost pins for source-addressed, ordered, simultaneous edits."""
from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True)
class Edit:
    old: bytes
    new: bytes
    intended: int
    starts: tuple[int, ...]


def check(source, edits):
    prev = -1
    for e in edits:
        if e.intended <= prev or e.intended not in e.starts:
            raise ValueError('inconsistent intended placement')
        if any(q < 0 or not source.startswith(e.old, q) for q in e.starts):
            raise ValueError('invalid source occurrence')
        if any(q >= r for q,r in zip(e.starts,e.starts[1:])):
            raise ValueError('expected distinct increasing starts')
        prev = e.intended + len(e.old)


def changes(source, e, q):
    """Compare single replacements after removing their common prefix and suffix."""
    p, q = sorted((e.intended,q))
    if p == q:
        return False
    n = len(e.old)
    return e.new + source[p+n:q+n] != source[p:q] + e.new


def one_side(source, edits, identities, backwards):
    """Return pin intervals for alternatives earlier in this direction."""
    n = len(edits)
    prev = []
    for i in range(n):
        e = edits[n-i-1] if backwards else edits[i]
        def orient(q):
            return len(source) - q - len(e.old) if backwards else q
        wanted = orient(e.intended)
        current = []
        bad = None
        k = 0
        for q in (reversed(e.starts) if backwards else e.starts):
            p = orient(q)
            if p > wanted:
                break
            while k < len(prev) and prev[k][0] < p:
                k += 1
            if i and not k:
                continue
            first = i if not i or k == len(prev) else prev[k-1][1]
            current.append((p + len(e.old),first))
            if p < wanted and (identities or changes(source,e,q)):
                bad = first
        # The actual start is always feasible and is last among these choices.
        assert current and current[-1][0] == wanted + len(e.old)
        if bad is not None:
            yield (n-i-1,n-bad-1) if backwards else (bad,i)
        prev = current


def intervals(source, edits, identities=False):
    check(source,edits)
    return [span for reverse in (False,True)
            for span in one_side(source,edits,identities,reverse)]


def hit(weights, spans):
    """Minimum additive point cost. Positions are zero-based, intervals closed."""
    n = len(weights)
    if any(w<0 for w in weights):
        raise ValueError('negative cost')
    need = [-1] * (n+1)
    for a,b in spans:
        need[b+1] = max(need[b+1],a)
    taken = [-1] * (n+1)
    candidates = deque([(-1,0)])
    limit = -1
    for i in range(n+1):
        limit = max(limit,need[i])
        while candidates[0][0]<limit:
            candidates.popleft()
        taken[i], val = candidates[0]
        val += weights[i] if i<n else 0
        while candidates and candidates[-1][1] > val:
            candidates.pop()
        candidates.append((i,val))
    chosen = []
    while taken[n]!=-1:
        n = taken[n]
        chosen.append(n)
    return val,tuple(reversed(chosen))


def optimize(source, edits, weights=None, identities=False):
    if weights is None:
        weights=[1]*len(edits)
    if len(weights)!=len(edits):
        raise ValueError('one cost per edit required')
    return hit(weights,intervals(source,edits,identities))
