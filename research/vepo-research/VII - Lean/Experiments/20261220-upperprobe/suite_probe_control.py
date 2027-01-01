"""Independent bounded check of word thresholds, ties and disappearance."""
from itertools import product
from range_sheet_control import families, distances
from range_order_control import answer


def passes(g,r):
    w,c,n=r
    z=answer(g,w)
    return z is not None and z[1]==c and z[0]<=n


def run(where,build=False):
    hits=checks=0
    for lo,hi,_ in families([(2,1),(2,0),(1,0),(0,2)]):
        for k in range(2,5):
            for w in product((1,2),repeat=k):
                ref=answer(hi,w)
                if ref is None:
                    assert answer(lo,w) is None
                    continue
                n,c=ref
                bit=passes(lo,(w,c,n))
                assert bit==all(distances(lo,x).get(c)==distances(hi,x)[c] for x in w)
                assert bit==(answer(lo,w)==ref)
                hits+=bit
                checks+=1
    for n,m in product(range(9),repeat=2):
        # An unscaled equality depends on tie priority.
        assert ((n,0)<(m,1))==(n<=m)
        assert ((n,1)<(m,0))==(n<m)
        for rank in (0,2):
            assert ((2*n,rank)<(2*m+1,1))==(n<=m)
    print(checks,"thresholds,",hits,"retained, 81 doubled cuts with both priorities")
