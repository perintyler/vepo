from batches import Schedule,Batches
from pilot import trees
from itertools import product
from guards import prefixes,Leaf
from git_replay import Index
from canopy import combined
from pooled import pareto
def tips(t,p=b'r'):
    if not t[1]:yield p
    for i,ch in enumerate(t[1]):
        yield from tips(ch,p+b'/'+str(i).encode())
def below(a,p):return a==p or p.startswith(a+b'/')
def host(data):
    i=Index()
    for p in data:i.change(p,Leaf(0o100755,b'x'))
    i.work.clear()
    return i
total=attempts=0
for n in range(1,7):
    for t in trees(n):
        names=list(tips(t))
        above=sorted({a for p in names for a in prefixes(p)})
        samples=[]
        for bits in product(range(3),repeat=len(above)):
            keys=[p+c for p,k in zip(above,bits) for c in (b'/u',b'/v')[:k]]
            samples.append((host(keys),True))
            if sum(bits)<=1:
                for p in names+above:
                    samples.append((host([p]+[q for q in keys if not below(p,q)]),False))
        prices=[]
        for labels in product(range(3),repeat=len(above)):
            first,second=[tuple(p for p,j in zip(above,labels) if j==k) for k in (1,2)]
            if any(below(a,p) for a in first for p in second):continue
            plan=Batches(names,Schedule(first,second))
            total+=1
            assert total<1000000
            prices.append(plan.profile)
            a,b,e,_=plan.profile
            pa=pb=0
            for i,good in samples:
                for external in (False,True):
                    assert attempts<2000000
                    attempts+=1
                    i.work.clear()
                    got,trace=plan.validate(i,external)
                    w=sum(trace)
                    assert w==sum(i.work.values()) and got==good
                    if external or any(i.counts[p] for p in first):
                        assert w<=a
                        pa=max(pa,w)
                    else:
                        assert w<=b
                        pb=max(pb,w)
                        if not i.files:assert w==e
            assert (pa,pb)==(a,b),(t,first,second,pa,pb,a,b)
        assert pareto(prices)==combined(names,3)
    print(n,total,attempts,flush=True)
