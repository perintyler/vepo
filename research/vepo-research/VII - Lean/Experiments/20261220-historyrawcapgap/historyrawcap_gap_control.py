"""Omit the n-symbol face in length n+1 raw checks."""
from itertools import combinations_with_replacement
from historyinterface_cap_control import project


def source(n,k):
    return [w for w in combinations_with_replacement(range(k),n+1) if len(set(w))>=2]


def run(where,build=False):
    total=0
    for k in [2,3,4]:
        for n in [k+1,k+2]:
            q=source(n,k)
            qs=project(q,k)
            for w in [[0]+list(range(n)),list(range(n+1))]:
                assert project([w],k,True)<=qs
                assert (1,n-1) in project([w],2)-project(q,2)
                total+=1
    print(total,"raw passes, each with a gap on two exposed IDs")
