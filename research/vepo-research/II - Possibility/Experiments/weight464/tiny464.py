from weight464 import *
from itertools import product
rng=Random(464)
L=Work()
cases=total=0
W={1:1,2:2,4:3}
assert hit([3],L,W)==1 and hit([3,6],L,W)==2
for n in range(1,8):
    words=list(map(bytes,product(b"ab",repeat=n)))
    for _ in range(20):
        a,b=[set(rng.sample(words,rng.randint(0,min(len(words),4)))) for _ in range(2)]
        c={w:rng.randint(1,10) for w in words if rng.randrange(2)}
        t=Dictionary(n,a,b,c,L)
        keep,chosen,e=minimum(t,L)
        possible=set(range(1<<n))
        for z in subsets(t.optional):
            d=t.fixed|z
            if not d:continue
            values=[sum(tab[d&m] for m,tab in row) for row in t.roots]
            opt=min(values)
            assert min(values[i] for i in chosen)==opt
            winners=sum(1<<i for i,cost in enumerate(values) if cost==opt)
            possible={x for x in possible if x&winners}
            total+=1
        assert (sum(entries(t,i) for i in chosen),len(chosen))==min((sum(entries(t,i) for i in range(n) if x>>i&1),x.bit_count()) for x in possible)
        cases+=1
print(cases,total,dict(L))
