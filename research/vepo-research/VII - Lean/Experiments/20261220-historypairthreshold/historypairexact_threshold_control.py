"""Both tie directions, anchoring at the other site if necessary."""
from historypairexact_chain_control import emit
from range_order_control import answer
from itertools import permutations


def run(where,build=False):
    cases=[]
    for x,y,z in permutations(range(3)):
        for k in range(2,9):
            cases.append((x,y,z,k))
    tests=[(x,y,2*k if z<x else 2*k+1) for x,y,z,k in cases]
    for ext,(x,y,z,k) in zip(emit(where,tests),cases,strict=True):
        left=[x,*range(3,k+2),z]
        right=[y,*range(40,40+k-1),z]
        h=list(zip(left,left[1:]))+list(zip(right,right[1:]))
        g=h+[(x,left[2])]
        assert answer(h+ext,[x,100])[1]==x
        assert answer(g+ext,[x,100])[1]==z
    print(len(cases),"separations across both ID orders")
