"""Realize every price by a directed path for both ID orders."""
from historypairexact_chain_control import emit
from range_order_control import answer


def run(where,build=False):
    keys=[(x,1-x,l) for x in (0,1) for l in range(1,26)]
    chains=dict(zip(keys,emit(where,keys),strict=True))
    total=0
    for n in range(1,13):
        for x in (0,1):
            y=1-x
            path=[x]+list(range(2,n+1))+[y]
            g=list(zip(path,path[1:]))
            assert answer(g,[x,y])==(n,y)
            for l in range(1,2*n+2):
                actual=answer(g+chains[x,y,l],[x,100])
                assert actual==min((n+1,y),(l,x))
                total+=1
    print(total,"chain queries over both ID orders")

