from cover463 import *
from itertools import product
rng=Random(463)
L=Work()
cases=total=0
assert hit([3,5],L)==1 and hit([2,4],L)==6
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
        assert len(chosen)==min(x.bit_count() for x in possible)
        cases+=1
print(cases,total,dict(L))
