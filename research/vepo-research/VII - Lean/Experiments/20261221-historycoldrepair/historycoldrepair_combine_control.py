"""Compare the shortest repair to every extension in a tiny policy model."""
from itertools import combinations
from historycoldguard_law_control import feasible
from historybranchhierarchy_repairs_control import expected


def paths(s,xs,p):
    # Distinguish the initial and terminal cuts of the original two-step trace.
    old=[((0,1+s%p,10),((s,False),(s,True)))]
    return old+[((0,1+x%p),((x,False),)) for x in xs]


def choices(free,b):
    for k in range(b+1):
        yield from map(set,combinations(free,k))


def direct(n,s,p,b):
    return [any(m<=xs and feasible(paths(s,xs,p),1)
                for xs in choices(set(range(1<<n))-{s},b))
            for m in expected(n,{s},{s})]


def run(where,build=False):
    count=0
    for s in range(4):
        for p in [1,2,3,4]:
            for b in range(5):
                assert direct(2,s,p,b)==[len(m)<=b and feasible(paths(s,m,p),1)
                                        for m in expected(2,{s},{s})]
                count+=3
    print(count,"existence decisions from all extensions")
