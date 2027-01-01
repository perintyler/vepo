"""Check both orders of the concrete detour at lengths up to 32."""
from historyunknown_raw_control import emit,answer,distances


def run(where,build=False):
    g=[(3,0),(3,2),(1,0)]
    h=g+[(2,1)]
    assert answer(g,[3,1])==answer(h,[3,1])==(2,0)
    assert 1 in distances(h,3) and 1 not in distances(g,3)
    cases=[(x,4-x,l) for x in (1,3) for l in range(1,33)]
    for (x,y,l),ext in zip(cases,emit(where,cases),strict=True):
        assert answer(g+ext,[x,100])==answer(h+ext,[x,100])
    print(len(cases),"coincident probes despite a reach change")
