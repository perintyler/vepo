"""Check cutoff adjustments with repeated inputs and a shared-relay control."""
from itertools import product
from pathlib import Path
import os
import tempfile


from relay_form_control import routed, routes, clean
from attached_price_control import best, words, word, examples


def cloned(B,s,w):
    k,p=routed(B,s,w[0])
    tips=list(range(2*k,2*k+len(w)))
    p.update({z:[x] for z,x in zip(tips,word(B+s,s,w),strict=True)})
    return p,tips


def run(where,build=True):
    cases=shifted=0
    for h,w,m in product(examples(),words(),range(5)):
        old=best(h,w)
        n=len(w)
        s=m+n
        p,v=cloned(3,s,w)
        got=best(routes(p,h),v)
        want=old if old and old[0]<=m else (m,3+s)
        assert got==(want[0]+3*n,want[1])
        p,v=cloned(3,m,w)
        if old and old[0]<=m and best(routes(p,h),v)[1]!=old[1]:
            shifted+=1
        cases+=1
    h=[[(0,0)],[(1,0)]]
    p,v=cloned(3,2,[0,0])
    assert best(routes(p,h),v)==(6,0)
    # Share the relay of the two tips, retaining a separate relay at the bottom.
    special,tail=[p[i][0] for i in v]
    shared=p[special][0]
    p[tail][0]=shared
    assert clean(p,h)
    assert best(routes(p,h),v)==(4,shared)
    assert shifted
    print(cases,"adjusted cutoffs,",shifted,"missed by unadjusted tests, shared relay wins")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="relay-3-") as folder:
        run(Path(folder))
