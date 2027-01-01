from recover import recover_once,sample_bound
from once import _emit
from itertools import product
from collections import Counter
from random import Random
rng=Random(830)
work=Counter()
def check(p,sites):
    k=len(p)
    names=list(range(k));rng.shuffle(names)
    def corrupt(on):
        if sum(1<<i for i in on) in sites:return ('!',)
        return _emit(p,on)
    q=recover_once(names,corrupt,range(1<<k),work=work)
    for m in range(1<<k):
        s={i for i in names if m>>i&1}
        assert _emit(p,s)==_emit(q,s),(p,q,names,s,sites)
    work.update(cases=1,centers=1<<k,errors=len(sites))
for v in product('ab',repeat=4):
    for site in range(16):
        check([(i,'',t) for i,t in enumerate(v)],{site})
for _ in range(800):
    k=rng.randint(0,6)
    p=[(i,*[''.join(rng.choices('aba',k=rng.randint(0,5))) for _ in range(2)]) for i in range(k)]
    sites=set(rng.sample(range(1<<k),((1<<k)-1)//8))
    check(p,sites)
print(work,flush=True)
# True order b then a. The incorrect order a then b is considered first.
def truth(s):return tuple('ba'[i] for i in [0,1] if 1-i in s)
def noisy(s):
    if 0 in s and 1 in s and sum(1<<(i-2) for i in s if i>=2)<bad:
        return tuple('ab')
    return truth(s)
for bad in (16,31,32):
    for m in (64,256,1024):
        c=Counter()
        for _ in range(100):
            try:
                q=recover_once(range(8),noisy,[rng.randrange(256) for _ in range(m)])
            except ValueError:
                c['reject']+=1
                continue
            if all(_emit(q,s)==truth(s) for s in [(),(0,),(1,),(0,1)]):
                c['correct']+=1
            else:
                c['wrong']+=1
        print(bad,m,c,flush=True)
print(sample_bound(8,1/16,.01))
