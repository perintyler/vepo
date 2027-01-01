"""Test ready schedules with a forbidden coordinate and explicit finite faults."""
from itertools import product
from pathlib import Path
import os
import tempfile


from relay_price_control import best, cloned, clean, routes
from attached_trials_control import graphs


def row(h,b):
    values=[]
    for s in range(2,7):
        p,v=cloned(b,s,[0,1])
        assert clean(p,h)
        values.append(best(routes(p,h),v)[1]==2)
    return tuple(values)


def run(where,build=True):
    base=[row(h,3) for h in graphs()]
    assert base==[(False,False,True,True,True),(False,False,False,False,True)]
    assert [row(h,20) for h in graphs()]==base
    candidates=[]
    for r,t in product(base,product(("ready","absent","busy"),repeat=5)):
        obs=tuple(b if a=="ready" else a for a,b in zip(t,r,strict=True))
        passing=frozenset(i for i,x in enumerate(obs) if x is True)
        candidates.append((obs,(t,passing)))
    cases=0
    for (a,p),(b,q) in product(candidates,repeat=2):
        assert (a==b)==(p==q)
        cases+=1
    # Insert a forbidden comparable pair. Mask it before constructing each code.
    from attached_legal_control import layout
    assert not clean(layout(3,4,0),graphs()[0])
    def project(tags,ok):
        t=tuple(v for v,allowed in zip(tags,ok,strict=True) if allowed)
        return t, frozenset(i for i,a in enumerate(t) if a=="ready" and base[0][i])
    masks=(True,)*5+(False,)
    for _,(t,_) in candidates:
        assert project(t+("busy",),masks)==project(t+("ready",),masks)
    # Erasing both distinguishing tests at one label band hides the difference there.
    killed={2,3}
    assert all(x==y for i,(x,y) in enumerate(zip(*base)) if i not in killed)
    assert row(graphs()[0],100)!=row(graphs()[1],100)
    print(cases,"safe code comparisons, same bits at higher cutoff, excluded tag control passed")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="relay-4-") as folder:
        run(Path(folder))
