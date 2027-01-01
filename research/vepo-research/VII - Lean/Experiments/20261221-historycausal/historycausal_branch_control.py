"""The first two optional successes force a choice before event three."""
from historyresidence_budget_control import step,ok,empty,fits,subsets,product


def eligible(src,f):
    return {k for i,k in enumerate(f) if fits(src,[i])}


def room(src,dst,f,n):
    return all(fits(dst,s) for s in subsets(sorted(eligible(src,f))) if len(s)<n)


def run(where,build=False):
    src=(1,0,(0,0))
    p=[(0,False),(1,False)]
    states=step(src,step(src,empty,*p[0]),*p[1])
    assert all(ok(src,p+[(k,True)]) for k in [0,1])
    assert all(not {0,1}<=s for s in states)
    assert room(src,src,(0,1),2) and not room(src,src,(0,1),3)
    print("two compatible suffixes require incompatible one-slot decisions")
