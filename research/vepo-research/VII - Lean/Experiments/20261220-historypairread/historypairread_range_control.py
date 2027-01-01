"""Exercise the initial interval for input and non-input winners."""
from itertools import permutations,product
from range_order_control import answer
from walk_local_control import distances


def run(where,build=False):
    arcs=list(permutations(range(3),2))
    counts=[0,0]
    for bits in product([False,True],repeat=6):
        g=[e for e,b in zip(arcs,bits) if b]
        c=max(n for x in range(3) for n in distances(g,x).values())
        for x,y in arcs:
            best=answer(g,[x,y])
            if best is None:
                continue
            n,z=best
            if z==x:
                x,y=y,x
            assert z!=x and ((1<=n<=c) if z==y else (2<=n<=2*c))
            counts[int(z==y)]+=1
    assert min(counts)>0
    print(counts,"third site and endpoint price intervals")
