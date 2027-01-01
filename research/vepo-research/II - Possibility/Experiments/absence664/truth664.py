from direct664 import *
from caller_projection import eliminate
from order_blocks import Work
from price_pruning import refuted
from collections import Counter
def truth(p,V,B,T,D):
    U,F,M=encode(V,B,D)
    w=Work()
    try:
        pending,R,archive=eliminate(V,sorted(F|T),w,1000000)
        if pending:raise ValueError(len(pending))
        assert all(abs(t) in U-V for r in R for t in r)
    except (OverflowError,ValueError) as exc:
        print('unknown',p,repr(exc),dict(w))
        return
    print('project',p,len(R),Counter(map(len,R)),dict(w))
    s=Work()
    unproved=[]
    try:
        for i in range(0,len(R),1024):
            rows=R[i:i+1024]
            proofs=refuted(sorted(F),[tuple(-t for t in r) for r in rows],s)
            unproved.extend(r for r,b in zip(rows,proofs) if not b)
        print('candidate',p,len(unproved),len(set().union(*map(set,unproved))),Counter(map(len,unproved)),dict(s))
    except OverflowError:print('incomplete',p,len(unproved),dict(s))
if __name__=='__main__':
    for args in trials():truth(*args)
