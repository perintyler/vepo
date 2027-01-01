from collections import Counter
from itertools import combinations,product
from random import Random
from equitable import layered
from syncprice import balanced
rng=Random(181)
out=Counter()
for n in range(1,6):
    pairs=list(combinations(range(n),2))
    for m in range(1<<len(pairs)):
        edges=[e for i,e in enumerate(pairs) if m>>i&1]
        rows=[0]*n
        for i,j in edges:
            rows[i]|=1<<j
            rows[j]|=1<<i
        anchor=max((s for s in range(1,1<<n) if all(s&~rows[i]==1<<i for i in range(n) if s>>i&1)),key=int.bit_count)
        b=anchor.bit_count()
        z=layered(rows,anchor)
        A=[i for i in range(n) if anchor>>i&1]
        B=[i for i in range(n) if not anchor>>i&1]
        best=n*n+1
        for colors in product(range(b),repeat=len(B)):
            p=dict(enumerate(A))
            assignment={v:k for k,v in p.items()}|dict(zip(B,colors))
            if all(assignment[i]!=assignment[j] for i,j in edges):
                best=min(best,sum(x*x for x in Counter(assignment.values()).values()))
        goal=balanced(n,b).cost
        if z is not None:
            assert best==goal==z.cost
        elif best==goal and not out[True,False]:
            print('miss',n,edges,anchor)
        out[best==goal,z is not None]+=1
print(sorted(out.items()))
large=0
for _ in range(500):
    b=rng.randint(2,12)
    n=rng.randint(b,b*5)
    rows=[0]*n
    for i,j in combinations(range(n),2):
        if j<b or (i%b!=j%b and rng.randrange(5)==0):
            rows[i]|=1<<j;rows[j]|=1<<i
    z=layered(rows,(1<<b)-1)
    if z:
        assert z.cost==balanced(n,b).cost
        large+=1
    assert layered(rows,(1<<b)-1,list(range(b,n))) is not None or n>2*b
print('seeded',large)
