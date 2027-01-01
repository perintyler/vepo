"""Detour pairs hidden below d+2, then exposed by bounded comparisons."""
from historydeep_distance_control import fork,schedules
from historyspan_key_control import challenge
from historyboth_entry_control import view
from walk_local_control import distances
from itertools import product


def run(where,build=False):
    n=0
    for k in range(3,10):
        h,g=fork(k)
        ceiling=max(t for graph in [h,g] for x in [0,1] for t in distances(graph,x).values())
        assert ceiling==k+1
        if k<=4:
            for fresh,edges in schedules(k-1):
                for w in product([0,1]+fresh,repeat=2):
                    assert view(h+edges,list(w))==view(g+edges,list(w))
                    n+=1
        assert challenge(where,h,g,[([0,1],[0,1],[0,1],100)])==(1,1)
    print(n,"agreements below the lower bound and seven separating tests")
