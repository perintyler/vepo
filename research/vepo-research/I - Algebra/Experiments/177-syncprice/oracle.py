from syncprice import clique,balanced
from random import Random
from collections import Counter
rng=Random(177)
def extensions(rows):
    x=[0]
    for r in rows:x += [v|r for v in x]
    return x
def static(rows):
    n=len(rows)
    needs=extensions(rows)
    choices=[{m for m in range(1<<n) if not (x&~m or m&~u)} for x,u in enumerate(needs)]
    def solve(b):
        if not b:return 0
        return 1+min(solve([s for s in b if m not in s]) for m in min(b,key=len))
    return solve(choices)
def test(rows,full):
    n=len(rows)
    D=sum(v.bit_count() for v in rows)
    c=clique(rows)
    assert c**D >= 1<<(n*n)
    k=(c-1).bit_length()
    assert D>=balanced(n,k).cost
    if D==balanced(n,k).cost:
        assert c==1<<k and len(set(rows))==k
        assert all(rows[i]==rows[j] for i,x in enumerate(rows) for j in range(n) if x>>j&1)
        assert max(x.bit_count() for x in rows)-min(x.bit_count() for x in rows)<=1
    if full:
        z=static(rows)
        assert c<=z<=len(set(extensions(rows)))
        return c==z,D==balanced(n,k).cost
counts=Counter()
for n in range(1,5):
    arcs=[(i,j) for i in range(n) for j in range(n) if i!=j]
    for mask in range(1<<len(arcs)):
        rows=[1<<i for i in range(n)]
        for e,(i,j) in enumerate(arcs):
            if mask>>e&1:rows[i]|=1<<j
        counts[test(rows,True)]+=1
print(sorted(counts.items()))
for i in range(2500):
    n=rng.randint(5,16)
    test([rng.randrange(1<<n)|1<<j for j in range(n)],False)
print('seeded',2500)
