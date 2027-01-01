from refine549 import *
from random import Random
from itertools import product
rng=Random(549)
w=Work()
for _ in range(500):
    n=rng.randint(1,9)
    C=[rng.sample(range(n),rng.randint(1,n)) for _ in range(rng.randint(0,15))]
    W=[rng.randint(1,5) for i in range(n)]
    v,k,y=hit(C,W,w)
    costs=[sum(a*b for a,b in zip(W,bits)) for bits in product([0,1],repeat=n) if all(any(bits[j] for j in c) for c in C)]
    assert (v,k)==(min(costs),costs.count(min(costs)))
    assert all(set(y).intersection(c) for c in C) and sum(W[i] for i in y)==v
    hard=[tuple(-1-j for j in c) for c in C]
    T=[[(j+1,)] for j in range(n)]
    Q,u,ways,loss=refine(hard,T,W,w)
    assert u==v and ways>=k
    if ways==1:
        fixed,I=extensions(set(range(1,n+1)),hard,T,loss,w)
        assert I[0]==k==1
print(dict(w))
