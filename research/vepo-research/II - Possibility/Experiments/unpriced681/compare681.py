from unpriced681 import *
from itertools import combinations
def compare():
    a,b,fixed,Q=setup()
    w=Meter()
    C,W=build(a,b)
    P=list(sorted(a.reference))
    keys=[next(iter(a.reference[c])) for c in P]
    candidates=0
    for bits in product([False,True],repeat=8):
        deviations={i for i,k in zip(Q,bits) if k}
        X=fixed|{i if a.x[i]!=(i in deviations) else -i for i in Q}
        inc=sum(n for i,n in zip(Q,[235,27,53,55,0,114,90,260]) if i in deviations)
        check=[]
        for j,(paths,bytes,flips) in enumerate(P):
            if j in (1,2,4,5):
                bytes+=inc
                if 1033 in deviations:bytes+=132 if j in (1,4) else -132
            check.append((paths,bytes,flips))
        assert check==[price(a,m,X) for m in keys]
        assert any(dominates(c,d) for c in check for d in check)==(1033 in deviations or inc>=96)
        if 1033 in deviations or inc>=96 or not deviations:continue
        if 1036 in deviations:
            assert deviations=={1036} and close(X,sorted(C),W,w) is None
            continue
        candidates+=1
        # a new mask with the same final source state as the old 17-flip repair at x
        m=keys[1]|deviations
        units,rows=close(X,sorted(C),W,w)
        H=set(map(frozenset,rows))
        for q in obligations(a,m):
            assert units.intersection(q) or any(-i in q for i in q) or frozenset(i for i in q if -i not in units) in H
        assert price(a,m,units)==(11,1960,17+len(deviations))
        assert not any(dominates(c,price(a,m,units)) for c in check)
        x=toggle(a.x,deviations)
        assert valid(x,b) and labels(x,a.prices)==labels(a.x,a.prices)
        ans=plans(x,a.F,a.D,a.K)
        outputs={frozenset(labels(toggle(x,z),a.prices)) for masks in ans.values() for z in masks}
        ref={frozenset(labels(toggle(a.x,z),a.prices)) for z in keys}
        print('same_input',sorted(deviations),len(ans),len(outputs),len(outputs-ref),len(ref-outputs))
    print('unpriced',candidates,dict(w))
if __name__=='__main__':compare()
