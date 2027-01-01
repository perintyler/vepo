from rungs import plan,records
from rechain import chain
from itertools import product,permutations,combinations
from random import Random
from consider import insert
from progress import _bits
count=cases=opt=0
def test(d):
    global count,cases,opt
    n=len(d)
    orders=[s for s in permutations(range(n)) if all(s.index(i)<=s.index(j) for j in s for i in _bits(d[j]))]
    if count+len(orders)**2>1000000:return False
    p=plan(d)
    assert p.producer in orders and p.consumer in orders
    assert tuple(records(p.producer,p.consumer))==p.records
    pair=d+tuple(x|(x<<n) for x in d)
    z=chain(pair,'A'*n+'B'*n,p.producer+tuple(n+i for i in p.consumer))
    assert set(z.foreign)=={(i,i+n) for i in p.records}
    best=n
    for a,b in product(orders,repeat=2):
        cost=sum(not any(a.index(i)>a.index(j) for i in b[:r]) for r,j in enumerate(b))
        best=min(best,cost)
    assert best==len(p.records)
    count+=len(orders)**2
    opt+=best
    cases+=1
    return True
for n in range(1,6):
    for d in product(*(range(1<<i,2<<i) for i in range(n))):
        if any(d[i]&~mask for mask in d for i in _bits(mask)):continue
        assert test(d)
    print(n,cases,count,opt,flush=True)
rng=Random(236)
for n in (6,7):
    for _ in range(40):
        d=insert(tuple(1<<i for i in range(n)),[e for e in combinations(range(n),2) if rng.random()<.45])
        if not test(d):break
    print(n,cases,count,opt,flush=True)
