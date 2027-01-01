from collections import Counter
from itertools import product
from math import factorial
from oblivious import distribution
from onlinevotes import Batcher
from progress import _bits
for n in (1,2,3):
    allx=(1<<n)-1
    states=[s for s in range(1<<(2*n)) if not (s>>n)&~s]
    freq=Counter()
    dynamic=0
    for path,w in distribution(n):
        z=Batcher((0,i,1<<i,(1<<i)|(1<<(n+i))) for i in range(n))
        s=0
        for i in path:
            t=s|(1<<i)
            freq[s,t]+=w
            dynamic+=w*len(z.step(i))
            s=t
    denom=n*factorial(n)**2
    assert dynamic==(2*n-1)*factorial(n)**2
    opts=[]
    for j in range(n):
        flexible=[s for s in states if s>>j&1 and not s>>(n+j)&1]
        forced=sum(1<<s for s in states if s>>(n+j)&1)
        masks=[]
        for pattern in range(1<<len(flexible)):
            vote=forced|sum(1<<flexible[i] for i in _bits(pattern))
            if n==3 and any(vote>>s&1 and not vote>>t&1 for s,t in freq): continue
            masks.append(sum(1<<i for i,(s,t) in enumerate(freq) if (vote>>s^vote>>t)&1))
        opts.append(masks)
    hist=Counter()
    weights=list(freq.values())
    for row in product(*opts):
        changed=0
        for m in row: changed|=m
        hist[sum(weights[i] for i in _bits(changed))]+=1
    assert min(hist)*2==(n+1)*denom
    print(n,len(freq),sum(hist.values()),hist[min(hist)],denom,min(hist),dynamic)
