from forced import capacity
from itertools import combinations,product
cases=selections=swaps=0
for n in range(1,5):
    arcs=list(combinations(range(n),2))
    for edges in range(1<<len(arcs)):
        d=[1<<i for i in range(n)]
        for j,(x,y) in enumerate(arcs):
            if edges>>j&1:d[y]|=d[x]
        for m in product((1,2),repeat=n):
            if sum(m)>6:continue
            gs=[((1<<r)-1)<<sum(m[:i]) for i,r in enumerate(m)]
            base=[sum(g for i,g in enumerate(gs) if I>>i&1) for I in range(1<<n) if all(not I>>j&1 or not d[j]&~I for j in range(n))]
            prices={}
            for k in product(*(range(r+1) for r in m)):
                masks=set(base)
                for i,kept in enumerate(k):
                    for v in range(kept):
                        masks|={a|(1<<(sum(m[:i])+v)) for a in masks}
                prices[k]=len(masks)
                selections+=1
            for k,z in prices.items():
                for x,y in arcs:
                    if d[y]>>x&1 and k[x]<m[x] and k[y]:
                        w=list(k);w[x]+=1;w[y]-=1
                        assert prices[tuple(w)]<=z
                        swaps+=1
            f=capacity(m,d)
            for t,(z,k) in enumerate(f.plans):
                assert sum(k)==t and prices[k]==z==min(a for p,a in prices.items() if sum(p)==t)
            cases+=1
print(cases,selections,swaps)
