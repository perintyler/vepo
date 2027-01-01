from ancestral import *
from itertools import product
from collections import defaultdict
cases=paths=checks=0
for n in range(1,5):
    for ps in product(*[[(j-1,)] if j==0 else [tuple(i-1 for i in range(j+1) if mask>>i&1) for mask in range(1,2<<(j))] for j in range(n)]):
        walks={-1:[()]}
        for j,row in enumerate(ps):walks[j]=[p+(j,) for i in row for p in walks[i]]
        for snapshots in product(range(4),repeat=n):
            v=(*snapshots,0)
            touches={(i,j):v[i]^v[j] for j,row in enumerate(ps) for i in row}
            cost={e:x.bit_count() for e,x in touches.items()}
            tab,_,_=catalog(ps,touches,cost,v[n-1])
            vals=defaultdict(list)
            for p in walks[n-1]:
                out=[]
                for x in range(4):
                    for i,j in arcs(p):
                        if (v[i]^x)&touches[i,j]:
                            x=None
                            break
                        x^=touches[i,j]
                    out.append(x)
                    checks+=1
                vals[tuple(out)].append((sum(cost[e] for e in arcs(p)),len(p),p))
                paths+=1
            assert len(tab)==len(vals)
            for m,r in tab.items():
                sig=tuple(None if x&(m|v[n-1]) else x|v[n-1] for x in range(4))
                assert r.count==len(vals[sig]) and (r.cost,len(r.path),r.path)==min(vals[sig])
            cases+=1
            assert checks<=1000000
    print(n,cases,paths,checks,flush=True)
