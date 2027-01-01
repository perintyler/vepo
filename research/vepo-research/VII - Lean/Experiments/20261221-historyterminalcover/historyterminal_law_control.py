"""Exhaust all additions and arbitrary subsets of a fixed probe list."""
from itertools import combinations
from historyterminal_bit_control import probes,read,distances,subsets


def run(where,build=False):
    edges=list(combinations(range(4),2))
    qs=[(x,3,k) for x in range(3) for k in range(1,4-x)]
    chains=probes(where,qs)
    graphs=list(subsets(edges))
    def mask(g):
        return sum(1<<i for i,q in enumerate(qs) if read(g,q,chains))
    tables={tuple(g):mask(g) for g in graphs}
    total=0
    for g in graphs:
        alt=[tables[tuple(h)]^tables[tuple(g)] for h in graphs if set(g)<set(h)]
        ds=[distances(g,x) for x in range(4)]
        seen=[sum(1<<i for i,(x,y,k) in enumerate(qs)
                  if ds[x].get(y,99)>k>=ds[x].get(a,99)+1+ds[b].get(y,99))
              for a,b in edges if (a,b) not in g]
        for choice in range(1<<len(qs)):
            assert all(s&choice for s in seen)==all(s&choice for s in alt)
            total+=1
    q=(0,3,2)
    a,b=(0,1),(1,3)
    # Singleton additions fail while the bundle is detected.
    assert [read(g,q,chains) for g in [[],[a],[b],[a,b]]]==[False,False,False,True]
    # The addition of b has a witness on [a], lost when a is removed.
    assert read([a],q,chains)==read([b],q,chains)!=read([a,b],q,chains)
    print(total,"reference and menu combinations, two negative controls")
