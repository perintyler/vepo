"""Compare the same policy on both graphs."""
from itertools import product
from historyviewloops_loops_control import overlay,small


def satisfies(p,arcs):
    return all((not h or k is not None and p[x]==k) and p[y] in (None,p[x],k)
               for x,(k,h),y in arcs)


def run(where,build=False):
    ts=small()[0]
    count=0
    for d in range(3):
        for t in ts:
            for u in ts:
                old,new,loops=overlay(t,u,d)
                for a,b in product((None,0,1),repeat=2):
                    p=[None,a,b]
                    assert satisfies(p,old+new)==satisfies(p,old+loops)
                    count+=1
    print(count,"fixed-policy comparisons")
