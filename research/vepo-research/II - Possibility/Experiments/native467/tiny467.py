from tree467 import *
from itertools import product
L=Work()
rng=Random(467)
total=0
for n in range(1,7):
    words=list(map(bytes,product(b"ab",repeat=n)))
    for _ in range(10):
        a,b=[set(rng.sample(words,rng.randint(0,min(4,len(words))))) for k in (0,1)]
        t=Dictionary(n,a,b,{w:rng.randint(1,10) for w in words if rng.randrange(2)},L)
        for v in range(1,1<<n):
            S=[i for i in range(n) if v>>i&1]
            opt=max(score(t,S,x|t.fixed) for x in subsets(t.optional))
            for flag in [False,True]:
                z,d=verify(t,S,L,flag)
                assert z==opt==score(t,S,d)
            total+=1
print(total,dict(L))
