"""Reconstruct old pair prices by the first appearance of the old ID."""
from historypairexact_chain_control import emit
from itertools import permutations,product
from walk_local_control import distances
from range_order_control import answer


def recover(where,graphs):
    tests=[]
    skipped=0
    for g,ids in graphs:
        k=max(d for i in ids for d in distances(g,i).values())
        for x,y in permutations(ids,2):
            old=answer(g,[x,y])
            if old is None:
                skipped+=1
                continue
            n,c=old
            if c==x:
                x,y=y,x
            tests.append((x,y,k,n,c,g))
    cases=[(x,y,d) for x,y,k,_,_,_ in tests for d in range(1,2*k+2)]
    unique=list(dict.fromkeys(cases))
    chains=dict(zip(unique,emit(where,unique),strict=True))
    for x,y,k,n,c,g in tests:
        wins=[answer(g+chains[x,y,d],[x,100])[1]==c for d in range(1,2*k+2)]
        index=wins.index(True) if any(wins) else len(wins)
        if not any(wins):
            assert c>x and n==2*k
        assert wins==[False]*index+[True]*(len(wins)-index)
        assert index-int(c>x)==n
    return len(tests),skipped


def run(where,build=False):
    arcs=list(permutations(range(3),2))
    graphs=[([e for e,b in zip(arcs,bits) if b],list(range(3))) for bits in product([0,1],repeat=6)]
    n,s=recover(where,graphs)
    assert s and n+s==384
    print(n,"scores reconstructed,",s,"absent pairs")
