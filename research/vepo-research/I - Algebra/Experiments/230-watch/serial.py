from itertools import permutations
from fractions import Fraction
from functools import partial
from localplan import network
from watch import Watch

class Order:
    def __init__(self,items):self.items=items
    def shuffle(self,x):
        if x:x[:]=self.items
calls=cases=0
for n in range(1,6):
    d=[1<<i for i in range(n)]+[(2<<n)-1]
    h=sum(Fraction(1,i+1) for i in range(n))
    orders=list(permutations(range(n)))
    cols=[0]*len(orders)
    for w in orders:
        total=0
        for k,seq in enumerate(orders):
            actor,=network(d,'a'*(n+1),range(n+1),factory=partial(Watch,rng=Order(w))).values()
            for i,j in enumerate(seq):
                assert actor.enabled==set(seq[i:])
                actor.complete(j)
                calls+=1
            assert actor.enabled=={n} and actor.inspected==n
            total+=actor.wakes
            cols[k]+=actor.wakes
            cases+=1
        assert total==len(orders)*h
    assert all(v==h*len(orders) for v in cols)
    print(n,h,cases,calls)
