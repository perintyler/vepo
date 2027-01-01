from itertools import combinations,product
from collections import Counter
from free import common,factor,splits
from lift import stages
from random import Random

def trial(X,c):
    c['cases']+=1
    D=common(X)
    plan,ranks=stages(X,c,1000000)
    got=tuple(common([''.join(x) for x in group]) for group in plan)
    assert got==factor(D),(X,plan,ranks,got,factor(D))
    assert set(ranks)=={0,max(map(len,D)),*(max(map(len,b)) for a,b in splits(D))}
    c['raw_tokens']+=sum(map(len,X))
    c['kept']+=sum(len(x) for group in plan for x in group)
    c['boundaries']+=len(plan)
    c['nontrivial']+=len(plan)>1
    assert c['cases']<=1000
s=[''.join(w) for n in range(4) for w in product('ab',repeat=n)]
c=Counter()
for k in range(1,4):
    for X in combinations(s,k):
        trial(X,c)
rng=Random(550)
for _ in range(420):
    trial([''.join(rng.choices('abc',k=rng.randint(2,9))) for _ in range(rng.randint(1,5))],c)
for X in [('ab','ba'),('aaa','aaa'),('abccdab','baccdba'),('abbc','abbac','bacb'),('aabbaa','aaabba')]:
    trial(X,c)
    print(X,stages(X))
print(c)
