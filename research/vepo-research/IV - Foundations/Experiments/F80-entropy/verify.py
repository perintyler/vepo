from fractions import Fraction as Q
from random import Random
from collections import Counter
from math import log2
from itertools import product,combinations

charged=0
def charge(k):
    global charged
    assert charged+k<=120000
    charged+=k
def members(t):
    return [i for i in range(t.bit_length()) if t>>i&1]
def sub(s):
    yield 0
    t=s
    while s:
        yield s
        s=(s-1)&t
def below(f,pi,eps):
    n=len(pi)
    full=(1<<n)-1
    charge(3**n+3*2**n)
    if n==1:return []
    alpha,t=min((f[s]/(s.bit_count()-1),s) for s in f if s.bit_count()>1)
    assert alpha>=-eps
    residue={s:f[s]-alpha*max(0,s.bit_count()-1) for s in f}
    envelope={s:min(residue[s|u] for u in sub(full^s)) for s in f}
    assert abs(envelope[t])<=eps
    masks=[t]+[1<<j for j in members(full^t)]
    nxt=[sum(pi[j] for j in members(mask)) for mask in masks]
    h={s:envelope[sum(masks[i] for i in members(s))] for s in range(1<<len(masks))}
    return [(alpha,pi)]+below(h,nxt,eps)
def check(f,n,eps=0):
    dec=below(f,[1<<i for i in range(n)],eps)
    for s,v in f.items():
        w=sum(a*max(0,sum(bool(s&part) for part in pi)-1) for a,pi in dec)
        assert w<=v+eps
        if s==(1<<n)-1:assert abs(w-v)<=eps
    return dec
def rank(X):
    basis={}
    for x in X:
        while x:
            i=x.bit_length()
            if i not in basis:
                basis[i]=x
                break
            x^=basis[i]
    return len(basis)
def H(X):
    freq=Counter(X)
    n=sum(freq.values())
    return -sum(v/n*log2(v/n) for v in freq.values())

rng=Random(80)
for n in range(2,7):
    for _ in range(6):
        labels=[rng.randrange(32) for i in range(n)]
        check({s:Q(rank([labels[i]^labels[j] for i,j in combinations(members(s),2)]))
               for s in range(1<<n)},n)
        # diameter in one dimension (max minus min)
        check({s:Q(max([abs(labels[i]-labels[j]) for i,j in combinations(members(s),2)]+[0]))
               for s in range(1<<n)},n)
print("exact",charged,flush=True)

for n in range(3,6):
    for _ in range(5):
        worlds=24
        prior=[() for j in range(worlds)]
        seen={s:list(prior) for s in range(1<<n)}
        dec=[]
        for mod in [2,3]:
            charge(2**n*worlds)
            labels=[[rng.randrange(mod) for i in range(n)] for j in range(worlds)]
            f={}
            for s in seen:
                obs=[tuple((row[i]-row[j])%mod for i,j in combinations(members(s),2)) for row in labels]
                f[s]=H(zip(prior,obs))-H(prior)
                seen[s]=[x+y for x,y in zip(seen[s],obs)]
            prior=seen[(1<<n)-1]
            dec+=check(f,n,1e-9)
        for s in seen:
            w=sum(a*max(0,sum(bool(s&part) for part in pi)-1) for a,pi in dec)
            assert w<=H(seen[s])+1e-9
            if s==(1<<n)-1:assert abs(w-H(seen[s]))<=1e-9
print("correlated",charged,flush=True)
pairs=list(product(range(3),repeat=2))
target=[(x+y)%3 for x,y in pairs]
for obs in ([x for x,y in pairs],[y for x,y in pairs],[(x-y)%3 for x,y in pairs]):
    assert abs(H(obs)+H(target)-H(zip(obs,target)))<1e-12
assert abs(H(pairs)-H(zip(pairs,target)))<1e-12
print("target",H(target),charged)

