from itertools import product,combinations,combinations_with_replacement
from collections import Counter
from library import box,nested,continuation
from uniform import solve
from guards import *
K=Leaf(7,b'k')
c=Counter()
def row(bits):
    touched=tuple(bytes([97+i]) for i,j in enumerate(bits) if j)
    return Plan(touched,(),tuple((bytes([97+i]),K) for i,j in enumerate(bits) if j==2))
U=[row(b) for b in product(range(3),repeat=3)]
t=row([2]*3)
for seq in combinations_with_replacement(U,3):
    boxes=[box(p,t) for p in seq]
    ok=not any(a.conflicts(b) for a,b in combinations(boxes,2))
    assert ok==bool(solve((p,t) for p in seq))
    c['joint',ok]+=1
t=row([2]*4)
masks=[frozenset(p for j,p in enumerate(t.roots) if i>>j&1) for i in range(16)]
for seq in product(*[[row(b) for b in product((1,2),repeat=k)] for k in range(5)]):
    boxes=[box(p,t) for p in seq]
    z=nested(seq,t)
    assert all(boxes[i].conflicts(boxes[j]) for i,j in combinations(z.witnesses,2))
    dp={0:0}
    for mask in masks:
        gain=sum(1<<i for i,b in enumerate(boxes) if b.accepts(mask))
        for key,value in list(dp.items()):
            dp[key|gain]=min(dp.get(key|gain,99),value+1)
    assert dp[31]==len(z.repairs)
    c['chains']+=1
for n in range(1,6):
    edges=list(combinations(range(n),2))
    for g in range(1<<len(edges)):
        graph=[e for j,e in enumerate(edges) if g>>j&1]
        target=row([2]*len(graph))
        boxes=[box(row([0 if u==x else 2 if u==y else 1 for x,y in graph]),target) for u in range(n)]
        assert all(boxes[i].conflicts(boxes[j])==((i,j) in graph) for i,j in edges)
        c['graphs']+=1
print(c)
