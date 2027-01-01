"""An alias across distinct traces may be needed at a shared label."""
from historyobligations_graph_control import models


def graph(ts,f,n):
    moves=[(i%n,f[x],b,(i+1)%n) for t in ts for i,(x,b) in enumerate(t)]
    return n,moves,[0]


def feasible(ts,f,n,cap):
    return next(models(*graph(ts,f,n),cap),None) is not None


def run(where,build=False):
    a=[(0,False)]
    b=[(1,False),(1,True)]
    cap=(1,1,(1,1))
    assert all(feasible([t],(0,1),3,cap) for t in [a,b])
    assert feasible([a,b],(0,0),3,cap) and not feasible([a,b],(0,1),3,cap)
    assert not feasible([b],(0,1),3,(1,1,(0,2)))
    assert not feasible([b],(0,1),1,cap)
    assert feasible([b],(0,1),3,(1,1,(999,1)))
    print("cross-trace alias, weight and start-merge controls")
