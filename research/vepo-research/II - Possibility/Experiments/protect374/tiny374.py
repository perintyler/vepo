from protect374 import *
from random import Random
rng=Random(373);n=0
for i in range(170):
    order=list(range(1,3+i%7));rng.shuffle(order)
    Q=set(rng.sample(order,rng.randrange(len(order)+1)))
    R=[tuple(x*rng.choice([1,-1])for x in rng.sample(order,rng.randint(1,len(order))))for _ in range(i%10)]
    M=compute(order,R,Q,Work())
    oracle=Counter()
    for bits in product([0,1],repeat=len(order)):
        S={i for i,b in zip(order,bits) if b}
        if valid(S,R):oracle[frozenset(S&Q)]+=1
        n+=1
    assert M==oracle
print(170,n)
print(compute([1,2,3,4],[],{2,4},Work()))
