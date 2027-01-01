"""Forcing a free stop at the old entry changes non-unit rows."""
from itertools import product


def winner(rows,w):
    ds=[rows[x] for x in w]
    return min(((sum(d[y] for d in ds),y) for y in set.intersection(*map(set,ds))),
               default=None)


def run(where,build=False):
    histories=[{1:{0:1,1:3},2:{0:1,1:t}} for t in (1,2)]
    left,right=histories
    assert all(left[x].keys()==right[x].keys() for x in (1,2))
    words=[w for k in range(2,7) for w in product((1,2),repeat=k)]
    assert all(winner(left,w)==winner(right,w)==(len(w),0) for w in words)
    ordinary=[dict(h) for h in histories]
    altered=[dict(h) for h in histories]
    for h in ordinary:
        h[3]={c:t+1 for c,t in h[1].items()}|{3:0}
    for h in altered:
        h[3]={3:0,1:1,0:2}
    assert [winner(h,[3,2]) for h in ordinary]==[(3,0)]*2
    assert [winner(h,[3,2]) for h in altered]==[(2,1),(3,0)]
    print(len(words),"pure scores agree. Free stopping changes the joint decision.")
