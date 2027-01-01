from itertools import product
from fractions import Fraction as F
from random import Random
from math import log2
rng=Random(155)
n,t=5,3
k=(n-1)//t
bits=range(n-1)
words=list(product((0,1),repeat=n-1))
ops=0
def tick(n):
    global ops
    ops+=n
    assert ops<380000
def decide(x,order):
    # Three waves with the second chosen on first-wave answers.
    first,a,b=order
    more=b if sum(x[i] for i in first if i<n-1)%2 else a
    times=[0 if i in first else 1 if i in more else 2 for i in range(n)]
    return {i for i in bits if times[i+1]<=times[i]}
def partitions(left,available,words):
    if left==0:return [(words,available)]
    j=rng.choice(available)
    tail=[i for i in available if i!=j]
    return sum((partitions(left-1,tail,[x for x in words if x[j]==b]) for b in [0,1]),[])
good=0
for _ in range(160):
    order=tuple({i for i in range(n) if rng.randrange(3)==0} for _ in range(3))
    q=rng.randrange(1,n)
    cuts={x:decide(x,order) for x in words}
    tick(n*len(words))
    groups=partitions(q,list(bits),words)
    for d in [F(1,2),F(1,4)]:
        mass={}
        for x,c in cuts.items():
            tick(n)
            mass[x]=0 if any(x[i] for i in c) else d**(x.count(0)-len(c))*(1-d)**x.count(1)
        assert sum(mass.values())==1
        lower=0
        for xs,free in groups:
            tick(n*len(xs))
            if not all(mass[x] for x in xs): continue
            good+=1
            z=sum(xs[0][i]==0 for i in bits if i not in free)
            assert z>=k and all(cuts[x].isdisjoint(free) for x in xs)
            a=d**(z-k)*(1-d)**(q-z)
            assert sum(mass[x] for x in xs)>=a
            lower+=a
        assert lower<=1
print('sound cylinder checks',good,'units',ops)
for alpha in [2,2.5,3,4,6,8,16,64]:
    p=(alpha/2-1)/(alpha-1)
    h=-p*log2(p)-(1-p)*log2(1-p) if p else 0
    print(alpha,alpha-(alpha-1)*h)
