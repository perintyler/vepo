from itertools import combinations_with_replacement,permutations,product
from flexible import requirements,sparse,layers
from progress import _bits
from random import Random
def orders(n):
    for cells in product(range(3),repeat=n*(n-1)//2):
        ds=[1<<i for i in range(n)]
        it=iter(cells)
        for j in range(n):
            for i in range(j):
                v=next(it)
                if v==1:ds[j]|=1<<i
                if v==2:ds[i]|=1<<j
        if any(ds[i]&~ds[j] for j in range(n) for i in _bits(ds[j])):continue
        paths=[]
        for seq in permutations(range(n)):
            x=0
            for i in seq:
                x|=1<<i
                if ds[i]&~x:break
            else:paths.append(seq)
        height=max(m.bit_count() for m in range(1<<n) if all(ds[j]>>i&1 or ds[i]>>j&1 for j in _bits(m) for i in _bits(m)))
        yield ds,paths,height
cases=refinements=checks=0
def cost(q):return sum(x.bit_count() for x in q)
def run(base,groups,allq):
    global cases,refinements,checks
    cases+=1
    rows=requirements(groups)
    real=[]
    for q,paths,height in allq:
        if any(a&~b for a,b in zip(base,q)):continue
        refinements+=1
        def ok(seq):
            global checks
            checks+=1
            for g in groups:
                end=min(max(seq.index(i) for i in _bits(d)) for c,d in g)
                start=max(seq.index(i) for c,d in g for i in _bits(c))
                if end<start:return False
            return True
        good=all(ok(s) for s in paths)
        assert good==all(any(q[j]>>i&1 for j in _bits(d)) for i,d in rows)
        if good:real.append((height,cost(q)-cost(base)))
    depth=layers(base,rows)
    best=sparse(base,rows)
    if not real:assert depth is None and best is None
    else:
        assert min(real)==(len(depth),sparse(base,rows,height=len(depth)).added)
        assert best.added==min(v for k,v in real)
    assert checks<=1000000
q3=list(orders(3))
votes=[(c,d) for d in range(1,8) for c in range(1,d+1) if not c&~d]
for g in combinations_with_replacement(votes,3):run([1,2,4],[g],q3)
print(len(q3),cases,refinements,checks)
rng=Random(223)
q4=list(orders(4))
for q,paths,h in q4:
    rows=[]
    for _ in range(2):
        g=[]
        for _ in range(2):
            c=rng.randrange(1,16)
            g.append((c,c|rng.randrange(16)))
        rows.append(g)
    run(q,rows,q4)
print(len(q4),cases,refinements,checks)
