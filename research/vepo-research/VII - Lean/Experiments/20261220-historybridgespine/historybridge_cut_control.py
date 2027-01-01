"""Check all distances, including intermediate vertices on the long spines."""
from graphlib import TopologicalSorter
from itertools import permutations
from historybridge_route_control import graphs,distances,answer


def run(where,build=False):
    cases=[(w,a,b) for w in [[1,0],[1,0,0],[2,0,2,3]]
           for a,b in permutations(sorted(set(w)),2)]
    for (w,a,b),(hi,lo,s,c,d,l,t) in zip(cases,graphs(where,cases),strict=True):
        order=TopologicalSorter()
        for i,j in hi:
            order.add(i,j)
        assert len(list(order.static_order()))<=t
        for x in set(w):
            full=distances(hi,x)
            reduced=distances(lo,x)
            assert full[c]==len(w)+1
            assert reduced=={y:n for y,n in full.items() if x!=b or y!=c}
            assert set(full)&set(w)==({a,b} if x==a else {x})
            if x==a:
                assert full[b]==l
        assert answer(hi,w)==(l-1,c)
        assert answer(lo,w)[0]==l-1 and answer(lo,w)[1]>c
    print(len(cases),"acyclic pairs, one hidden edge removed and one visible input distance lost")
