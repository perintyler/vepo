from itertools import product
from collections import defaultdict
def check(s,t):
    n=len(s)
    d=list(range(2*n))
    def root(i):
        while d[i]!=i:
            i=d[i]
        return i
    for name in range(3):
        a=[j for j,v in enumerate(s) if v!=name]
        b=[n+j for j,v in enumerate(t) if v!=name]
        for x,y in zip(a,b):d[root(x)]=root(y)
        a=[j for j,v in enumerate(s) if v==name]
        b=[n+j for j,v in enumerate(t) if v==name]
        for x,y in zip(a,b):d[root(x)]=root(y)
    for j in range(n):
        if root(j)!=root(j+n):
            F=[('ab'[int(root(x)==root(j))],i) for x,i in enumerate(s)]
            G=[('ab'[int(root(x+n)==root(j))],i) for x,i in enumerate(t)]
            for p in product((0,1),repeat=3):
                out=lambda f:''.join(c for c,v in f if p[v])
                assert (out(F)!=out(G))==all(p)
            print('found',F,G)
            raise SystemExit
count=0
for n in range(3,9):
    rows=defaultdict(list)
    for s in product(range(3),repeat=n):
        k=tuple(s.count(i) for i in range(3))
        if min(k):
            rows[k].append(s)
    for group in rows.values():
        for s in group:
            if not s.index(0)<s.index(1)<s.index(2):continue
            for t in group:
                count+=1
                if count>400000:raise SystemExit
                check(s,t)
    print(n,count)
