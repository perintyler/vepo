from repeat466 import *
from itertools import product
rng=Random(466)
L=Work()
checks=0
for n in range(1,7):
    words=list(map(bytes,product(b"ab",repeat=n)))
    for _ in range(15):
        a,b=[set(rng.sample(words,rng.randint(1,min(4,len(words))))) for k in (0,1)]
        c={s:rng.randrange(1,9) for s in words if rng.randrange(2)}
        t=Dictionary(n,a,b,c,L)
        result=local(t,L,15)
        masks=[x for x in subsets(t.optional) if x|t.fixed]
        tables=[[sum(z[x&m] for m,z in row) for row in t.roots] for x in masks]
        E={1<<i:entry_count(t,i) for i in range(n)}
        def worst(s):
            return max(min(row[i] for i in range(n) if s>>i&1)-min(row) for row in tables)
        opt=[(worst(s),sum(E[i] for i in bits(s)),s.bit_count()) for s in range(1,1<<n)]
        for j,(v,q,s) in enumerate(result):
            assert worst(s)<=j and (v,q)==min((w,k) for d,w,k in opt if d<=j)
            checks+=1
        dp=combine({1:result,2:result},15,L)
        for j,x in enumerate(dp):
            assert x[:2]==min((w+z,k+r) for d,w,k in opt for e,z,r in opt if d+e<=j)
print(checks,dict(L))
