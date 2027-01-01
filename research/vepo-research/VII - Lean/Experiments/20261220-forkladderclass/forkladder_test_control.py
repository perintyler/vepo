"""Compare a joint verdict with the pure-word criterion beyond maximal length."""
from itertools import combinations_with_replacement
from forkladder_shape_control import batch,observe,member
from range_order_control import answer
from forktoll_maxima_control import chain


def run(where,build=False):
    ids=[2,3,4]
    g=[(x,1) for x in ids]
    faults=[g,g[1:]+[(2,5),(5,1)],g+[(3,0),(4,0)],g+chain(2,4,5,2),g+chain(2,4,5,3)]
    results=batch(where,[(ids,p,9,1,3) for p in faults])
    base,deleted,shared,end,miss=results
    assert base[3][:2]==shared[3][:2] and base[3][2]!=shared[3][2]
    assert base[3][2]==deleted[3][2] and base[3][1]!=deleted[3][1]
    assert [r[0] for r in results]==[True,False,False,False,True]
    assert not member(ids,faults[-1],1)
    ext=base[1][len(g):]
    raw=base[2]
    words=[u for n in range(2,5) for u in combinations_with_replacement(ids,n)]
    ref=[answer(g,u) for u in words]
    optional=g+[(2,0),(3,0),(4,0),(2,3),(3,2)]
    passed=0
    for mask in range(256):
        es=[e for k,e in enumerate(optional) if mask>>k&1]
        _,a,b=observe(es+ext,raw)
        ok=a[1]==b[1]==1
        assert ok==([answer(es,u) for u in words]==ref)
        passed+=ok
    print(256*len(words),"pure scores",passed,"positive verdicts and one out-of-cover miss")
