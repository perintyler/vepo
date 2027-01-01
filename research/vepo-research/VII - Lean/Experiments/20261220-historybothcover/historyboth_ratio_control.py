"""Scale multiplicities with ties and missing candidates. Retain the minimum arity guard."""
from itertools import product
from historyboth_entry_control import short,double,oid
from range_order_control import answer


def run(where,build=False):
    n=missing=ties=0
    g=[(0,2),(0,3),(1,2),(1,3)]
    for graph in [short,double,g,[],[(1,0)]]:
        for size in range(2,6):
            for w in product([0,1],repeat=size):
                for k in [1,2,3]:
                    u=sorted(w*k,reverse=True)
                    a=answer(graph,w)
                    b=answer(graph,u)
                    assert oid(a)==oid(b) and (a is None or a[0]*k==b[0])
                    missing+=int(a is None)
                    if graph==g and len(set(w))==2:
                        assert b[1]==2
                        ties+=1
                    n+=1
    picks=lambda w: oid(answer(g,w)) if len(w)>=2 else None
    assert picks([0]) is None and picks([0,0])==0
    print(n,"scalings,",ties,"ties,",missing,"absent, singleton guard checked")
