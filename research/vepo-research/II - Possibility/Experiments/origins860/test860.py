from origins860 import *
from itertools import product
from random import Random
from repair_rules import TRUE,labels,valid
from collections import defaultdict
def check(A,H,K):
    truth=defaultdict(int)
    obs={i:q for i,(p,q,v) in enumerate(K)}
    for bits in product([True,False],repeat=len(A)):
        f=dict(zip(A,bits))
        if valid(f,H):
            d=sum(f[i]!=A[i] for i in A)
            truth[frozenset(labels(f,obs))]|=1<<d
    h=compute(A,H,K,Budget())
    assert h==Counter(truth.values()),(A,H,K,h,truth)
    return h
rng=Random(859)
def row():return tuple(rng.choice([1,2,3,4,-1,-2,-3,-4,TRUE,-TRUE]) for _ in range(rng.randrange(1,4)))
for _ in range(500):
    check({i:rng.choice([False,True]) for i in range(1,5)},{row() for i in range(rng.randrange(8))},[(0,row(),1) for j in range(rng.randrange(7))])
A={1:False,2:False}
assert check(A,{(1,2)},[(0,(1,),1)])=={2:1,6:1}
assert check(A,{(1,-2),(-1,2)},[])=={5:1}
print('502 exact cases checked')
for n in [1,2,8,100]:
    c=Packed(Budget())
    u=UNIT
    for i in range(n):u=c.plus(u,u)
    assert c.expand({1:u},{1:1},n)=={1:1<<n}
    assert ((1<<n)&((1<<n)-1))==0
