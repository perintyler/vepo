"""Enumerate sorted block sizes, compare explicit schedules to a small DP."""
from functools import cache


def blocks(b, cap):
    if b == 0:
        yield ()
        return
    for i in range(min(cap, 2**(b-1)), -1, -1):
        for tail in blocks(b-1, i):
            yield (i,)+tail


@cache
def best(v, r, early, late):
    if not v:
        return 0
    return max(min(v[0], (2**i-1)*2**r + 2**j-1)
               + best(v[1:], r, early-i, late-j)
               for i in range(early+1) for j in range(late+1))


def scores(v):
    b = len(v)
    j = max(k for k in range(2, b+1) if v[0] <= 2**(b-k+1))
    if j == b:
        return [sum(v)]*4
    c = 2**(b-j)
    return [sum(v[:j]), sum(min(x,c) for x in v[:j])+v[j],
            min(v[0],3*c//2)+sum(min(x,c//2) for x in v[1:j])+min(v[j],c//2-1),
            sum(v[:j-1])+min(c-1,v[j-1])+min(1,v[j])]


for b in range(2, 7):
    total = lifted = 0
    examples = []
    for v in blocks(b, 2**b):
        if sum(v) < 3:
            continue
        total += 1
        p = scores(v)
        old, new = max(p[:3]), max(p)
        if 7*old < 5*(sum(v)+1):
            lifted += 1
        assert 7*new >= 5*(sum(v)+1)
        if b <= 5 or new > old:
            assert new <= max(best(v, r, b-r, r) for r in range(b+1))
        if 7*new == 5*(sum(v)+1):
            examples.append(v)
    print(b, total, "three miss", lifted, "tight four", len(examples), examples[:3])
assert max(best((3,2,1), r, 3-r, r) for r in range(4)) == 5
assert scores((3,1,1)) == [4,4,4,5]
assert scores((6,3,2,1)) == [9,9,9,10]
