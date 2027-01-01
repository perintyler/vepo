"""Check the parent order and a deliberate shortcut between private chains."""
from historydag_cut_control import emit,answer,distances


def run(where,build=False):
    cases=[([0,1]+[2]*n,a) for n in range(1,6) for a in [0,1,2]]
    for (w,a),(hi,lo,s,c,b,l) in zip(cases,emit(where,cases),strict=True):
        def rank(x):
            return x//b if x%b in w else l+1
        assert all(rank(x)<rank(y) for x,y in hi)
        assert len(lo)==len(set(lo)) and len(hi)==len(set(hi))
        assert all(x not in w and y not in w for x,y in set(hi)-set(lo))
        assert all(set(distances(hi,x))&set(w)=={x} for x in set(w))
        # A shared first slot would be a much cheaper common destination.
        bad=hi+[(x,b) for x in [1,2]]
        assert answer(bad,w)==(len(w),b)
    print(len(cases),"acyclic hidden deletions, common-slot negative controls")
