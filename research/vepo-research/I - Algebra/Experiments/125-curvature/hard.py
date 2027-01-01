from itertools import combinations, product
from collections import Counter
from curvature import pinned_split
C=Counter()
for n in range(1,5):
    all_edges=list(combinations(range(n),2))
    for mask in product((0,1),repeat=len(all_edges)):
        edges=[e for e,m in zip(all_edges,mask) if m]
        cut=max(sum(x[i]!=x[j] for i,j in edges) for x in product((0,1),repeat=n))
        size,pins,pairs,offset=pinned_split(n,edges)
        assert all(0<=a<b<size for a,b in pairs)
        terms=[(a,b,w) for (a,b),w in Counter(pairs).items()]
        opt=10**6
        triples=[(i,j,k) for i,j,k in product(range(3),repeat=3) if i<=1<=k and i<=j<=k]
        for jobs in product(triples,repeat=n):
            a,b,c=zip(*jobs)
            x=(0,*a,1,*b,*c,2)
            assert len(x)==size and all(x[i]==t for i,t in pins.items())
            assert all(x[i]<=x[j] for i,j,w in terms)
            cost=sum(w for i,j,w in terms if x[i]!=x[j])
            opt=min(opt,cost)
            if cost<=offset-cut:
                assert b==tuple(2*v for v in a) and c==tuple(1+v for v in a)
            C.update(labels=1)
        assert opt==offset-cut
        C.update(graphs=1)
print(C)
