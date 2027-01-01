from collections import Counter
from random import Random
from itertools import product
from math import comb
from distance import instance,bound
rng=Random(135)
C=Counter()
p=2
m=4*p-2
words=range(1<<m)
targets=[x for x in words if x.bit_count()==2*p-1]
for t in [None,*targets]:
    model=instance(m,2*p,t)
    assert all(i<=j for i,j,w in model.terms)
    for a,b in product(words,repeat=2):
        x=model.encode(a,b)
        want=((a^b).bit_count()-2*p)**2
        if t is not None:want*=(a^t).bit_count()+(b^t).bit_count()
        assert model.value(x)==want
        if want==0:assert (a^b).bit_count()==2*p or t==a==b
        C.update(encodings=1,winners=want==0)
    x=model.encode(t or 0,t or 0)
    for i in range(len(x)):
        y=list(x)
        if i%len(model.features)>=m:
            y[i]^=1
            assert model.value(y)>0
            C.update(single=1)
    for _ in range(160):
        y=rng.choices((0,1),k=len(x))
        assert model.value(y)>0
        C.update(random=1)
for p in [2,3,5,7,11,13,17,31,61,127]:
    m=4*p-2
    k,b=bound(p)
    print(p,m,2*sum(comb(m,j) for j in [1,2,3]),k//b)
print(C)
