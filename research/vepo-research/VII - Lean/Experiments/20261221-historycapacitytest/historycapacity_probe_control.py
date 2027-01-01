"""Slot maxima alone miss a merge that changes weighted requirements."""
from historycapacity_systems_control import product,transfers
from historyresidence_budget_control import fits


def run(where,build=False):
    a=[{0},{1},{0,2}]
    b=[{0,1},{0,2}]
    assert max(map(len,a))==max(map(len,b))==2
    assert transfers(b,a) and not transfers(a,b)
    cap=(2,1,(1,1,0))
    assert all(fits(cap,s) for s in a) and not all(fits(cap,s) for s in b)
    count=0
    sets=[{i for i in range(5) if (1<<i)&z} for z in range(32)]
    for v,w in product(sets,sets[1:]):
        probe=(5,len(w)-1,tuple(int(i in w) for i in range(5)))
        assert fits(probe,v)==(not w<=v)
        count+=1
    print(count,"probe pairs and a slot-preserving merge")
