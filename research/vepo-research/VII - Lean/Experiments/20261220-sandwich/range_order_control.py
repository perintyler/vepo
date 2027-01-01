"""Verify upper winning-cell use against full finite word signatures."""
from itertools import product
from range_sheet_control import families, distances


def answer(g,w):
    ds=[distances(g,x) for x in w]
    return min(((sum(d[c] for d in ds),c) for c in set.intersection(*(set(d) for d in ds))),
               default=None)


def run(where,build=False):
    words=[w for n in range(2,5) for w in product([1,2],repeat=n)]
    checked=unchanged=moved=0
    for lo,hi,fam in families([(1,0),(2,0),(2,1),(0,2)]):
        sig=lambda g:[answer(g,w) for w in words]
        upper=sig(hi)
        same=sig(lo)==upper
        assert same==all(sig(g)==upper for g in fam)
        cells={(x,r[1]) for w,r in zip(words,upper) if r for x in w}
        assert same==all(distances(lo,x).get(c)==distances(hi,x)[c] for x,c in cells)
        moved+=int(same and any(distances(lo,x)!=distances(hi,x) for x in (1,2)))
        checked+=1
        unchanged+=same
    lo=[(4,2),(2,0),(5,3),(3,0)]
    mid=lo+[(4,1),(5,1)]
    hi=mid+[(4,0),(5,0)]
    assert [answer(g,[4,5]) for g in (lo,mid,hi)]==[(4,0),(2,1),(2,0)]
    # Two correlated possibilities. Only their unrealizable union has a common candidate.
    x,y=[(1,0)],[(2,0)]
    assert sig(x)==sig(y) and sig(x+y)!=sig(x)
    assert moved
    print(checked,"bounded word intervals,",unchanged,"uniform,",moved,"hidden changes, ID-only flip")
