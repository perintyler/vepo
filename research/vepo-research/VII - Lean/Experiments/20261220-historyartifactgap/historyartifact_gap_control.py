"""Inspect graph pairs for direct and ordinary misses on raw and projected tests."""
from historyartifact_mark_control import packets,distances
from historyboth_entry_control import view


def run(where,build=False):
    cases=[(0,0,[[2,2,3]],[[2,3]]),(0,1,[[2,2,3]],[[0,1,2]]),
           (1,0,[[0,1]],[[0,0,1]]),(2,1,[[0,1]],[[0,1,2]])]
    for j,(ids,h,g) in enumerate(packets(where,cases)):
        a,b=ids
        assert (b in distances(h,a))==(j<2)
        assert (b in distances(g,a))==(j<2)
        w=[a,b] if j<2 else [a,a,b]
        assert view(h,w)!=view(g,w)
        if j%2:
            tips=[1000,1001,1002]
            assert max(max(e) for e in h)<tips[0]
            e=list(zip(tips,w))
            if len(w)==2:
                # The extra tip reaches the first, leaving the second and third on the maximal list.
                e.append((tips[2],tips[0]))
                assert view(h+e,tips)[0]==tips[1:]
            assert view(h+e,tips)!=view(g+e,tips)
    print("direct and ordinary deletions for both raw and projected queries")
