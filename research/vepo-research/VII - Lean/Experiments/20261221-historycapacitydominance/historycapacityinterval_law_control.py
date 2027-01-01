"""Use only low assignments and each full target row on small graphs."""
from historycapacityinterval_range_control import profile,cases,decisions,product,criterion


def run(where,build=False):
    count=0
    ps=list(map(profile,cases()))
    for m,lo,hi in product(range(4),[(1,0),(1,1)],[(2,3),(1,2)]):
        for j,t in enumerate(ps):
            caps=set(product(range(3),range(m,max(m,sum(lo))+1),[lo]))
            for row in t or []:
                val=sum(hi[k] for k in row)
                if val>m:
                    w=tuple(hi[k] if k in row else lo[k] for k in range(2))
                    caps.update((n,val-1,w) for n in range(3))
            for i,s in enumerate(ps):
                assert all(not decisions(c)[i] or decisions(c)[j] for c in caps)==criterion(s,t,m,lo,hi)
                count+=1
    print(count,"whole-row endpoint checks")
