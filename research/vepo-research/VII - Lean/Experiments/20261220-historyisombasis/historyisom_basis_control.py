"""Compare every equivalent minimal list in the nine-word fixture."""
from historybasis_list_control import N,indices,items,implies,minimal
from historyinterface_cap_control import profile


def run(where,build=False):
    tops={}
    for p in range(1<<N):
        if minimal(p,p):
            keys=[profile(items[i]) for i in indices(p)]
            assert len(set(keys))==len(keys)
            tops[p]=tuple(sorted(keys))
    cases=0
    for p in range(1<<N):
        bases=[q for q in tops if implies(q,p) and implies(p,q)]
        assert len({tops[q] for q in bases})==1
        for i,w in enumerate(items):
            occurs=any(q>>i&1 for q in bases)
            peak=len(set(w))>=2 and implies(p,1<<i) and all(
                not (implies(p,1<<j) and implies(1<<j,1<<i)) or implies(1<<i,1<<j)
                for j in range(N))
            assert occurs==peak
            cases+=1
    print(len(tops),"minimal lists,",cases,"occurrence tests")
