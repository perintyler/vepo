"""Exhaust small sets and stress header overhead and dense subblocks."""
from collections import Counter
from itertools import combinations
from math import comb, exp, expm1, log
from random import Random

from feedback import Feedback

if not __debug__: raise RuntimeError
charge=Counter(reserved=15000)
def tick(key,n=1):
    if charge.total()+n>150000: raise RuntimeError("aggregate")
    charge[key]+=n


def trial(h,k,t,b,work,examples):
    params=(h,k,t,b)
    make=lambda: Feedback(*params,max_work=work,charge=lambda cost:tick("greedy",cost))
    a,b=make(),make()
    widths=[]
    for missed in examples:
        tick("case")
        bits=a.encode(missed)
        result=b.decode(bits)
        assert set(missed)<=result and len(result)<=t
        widths.append(len(bits))
    print(params,work,len(widths),min(widths),max(widths),
          "exact rank bits for k",(comb(h,k)-1).bit_length(), "tables",len(a.books))


for params in [(8,2,4,2),(9,4,6,2),(9,4,8,1),(10,4,5,3),(8,4,4,1),(12,3,6,2)]:
    h,k,t,b=params
    trial(*params,1100,(x for j in range(k+1) for x in combinations(range(h),j)))
trial(6,2,3,2,None,combinations(range(6),2))
rng=Random(29)
for h,k,t,b in [(256,16,64,4),(1024,32,256,2),(4096,12,512,3),(4096,32,32,8)]:
    tests=[list(range(k)),list(range(h-k,h)),[],[j*h//k for j in range(k)]]
    tests+=[rng.sample(range(h),rng.randrange(k+1)) for _ in range(50)]
    trial(h,k,t,b,0,tests)
for tau in [.01,.1,.25,1,2,5,12]:
    z=tau/(-expm1(-tau))
    u=z/tau
    def f(v):
        return v*log(v)-(v-1)*log(v-1)
    assert abs(z-f(u)-log(expm1(tau)))<1e-9
    for scale in [.0001,.01,.1,.5,.9,1,1.1,2,10,100]:
        tick("test")
        y=1+(u-1)*scale
        assert tau*y-f(y)>=z-f(u)-1e-10
    print("transition",tau,round(z,7),round(u,7))
print(charge,charge.total())

