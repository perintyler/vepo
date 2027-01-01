"""Deterministic task sets, words, composite moduli, and sampling controls."""
from collections import Counter
from itertools import combinations
from math import gcd
from random import Random
from grid import GridDispatch

if not __debug__: raise RuntimeError
counts=Counter(reserve=16000,first_run=58000)
def tick(key):
    if counts.total()>=175000: raise RuntimeError("cap")
    counts[key]+=1

rng=Random(39)
for h,b,kmax in [(4,1,4),(7,4,5),(9,9,3),(16,10,3),(36,12,2),(38,12,2),(30,14,3)]:
    send=GridDispatch(h,b)
    receive=GridDispatch(h,b)
    groups={}
    for k in range(kmax+1):
        for s in combinations(range(h),k):
            tick("mask")
            word=send.encode(s)
            pool=receive.decode(word)
            assert len(word)==b and set(s)<=set(pool) and 0<len(list(pool))<=pool.bound
            assert pool.sample(rng.randrange) in pool
            if pool.normal:
                assert len(pool.normal)==k
                m=pool.modulus
                assert gcd(m,*pool.normal)==1
                assert sum(i in pool for i in range(m**k))==m**(k-1)
            groups[k]=pool.modulus
    print("masks",h,b,groups)

for b,h in [(1,5),(5,10),(9,13),(12,36),(12,37),(14,40)]:
    d=GridDispatch(h,b)
    valid=0
    charged=Counter()
    for rank in range(2**b):
        tick("word")
        try:
            pool=d.decode(format(rank,f"0{b}b"))
        except ValueError:
            continue
        valid+=1
        charged.update(pool)
        assert 1<=len(set(pool))<=pool.bound
    assert len(charged)==h and len(set(charged.values()))==1
    print("words",h,b,valid,"degree",charged[0])
d=GridDispatch(36,12)
word=d.encode([0,15])
r=d.decode(word)
print("composite",word,r,sorted(r))
assert all(gcd(6,j)>1 for j in r.normal) and len(set(r))==6
four=d.decode(d.encode([0,1,2,3]))
assert set(range(4))<=set(four) and len(four.normal)==4
assert set(d.decode(d.encode(range(6))))==set(range(36))
assert d.encode([5,5])==d.encode([5])
for h,b in [(100,16),(10**6,32),(10**18,64)]:
    for k in [1,2,3,4,6,8,10,15,18]:
        d=GridDispatch(h,b)
        for _ in range(12):
            tick("sparse")
            mask=rng.sample(range(h),k)
            r=d.decode(d.encode(mask))
            assert all(i in r for i in mask)
            tick("draw")
            assert r.sample(rng.randrange) in r
        print(h,b,k,r.modulus,r.bound)
print(counts,counts.total())

