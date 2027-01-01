"""Compare signatures for old-only injections and padded named words."""
from itertools import permutations
from historyboth_entry_control import view,short,double
from range_order_control import distances


def signature(g,w,ids):
    return [view(g,[p[i] for i in w]) for p in permutations(ids,len(set(w)))]


def run(where,build=False):
    graphs=[short,double,[],[(0,1)],[(1,0)],[(0,2),(1,3)]]
    checks=0
    for w in [[0,1],[0,0,1],[0,1,2],[0,1,0,2],[0,1,2,3]]:
        keys=[([j in distances(g,i) for i,j in [(0,1),(1,0)]],signature(g,w,[0,1]))
              for g in graphs]
        full=[signature(g,w,[0,1,5,6,7,8]) for g in graphs]
        for i,j in permutations(range(len(graphs)),2):
            assert (keys[i]==keys[j])==(full[i]==full[j])
            checks+=1
    assert view(short,[0,1])!=view([], [0,1])
    assert view(short,[0,1,5])==view([], [0,1,5])
    print(checks,"mixed key checks, visible reach alone loses old-only winner")
