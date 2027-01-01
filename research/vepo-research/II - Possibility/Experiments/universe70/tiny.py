from charge import *
import random,math,itertools
r=random.Random(7001)
w=Counter()
for _ in range(140):
    m=r.randint(1,4)
    Q=r.randint(1,9)
    E=r.randint(0,7)
    menus=[[(r.randrange(5),r.randrange(2)) for _ in range(r.randint(1,3))] for h in range(m)]
    offers={}
    for p,row in enumerate(menus):
        offers[p]=[(c,sum(i<=c and not j for i,j in row),sum(i<=c for i,j in row)) for c in sorted(set(i for i,j in row))]
    ans=allocate(offers,E,Q,w)
    gold=[0]*(Q+1)
    for masks in itertools.product(*(range(1,1<<len(row)) for row in menus)):
        w['menus']+=1
        sel=[[a for j,a in enumerate(row) if mask>>j&1] for mask,row in zip(masks,menus)]
        cost=sum(max(c for c,b in row) for row in sel)
        if cost>E: continue
        q=sum(b for row in sel for c,b in row)
        for t in range(q,Q+1): gold[t]=max(gold[t],math.prod(map(len,sel)))
    assert gold==[x[0] for x in ans],(menus,offers,gold,ans)
    assert w['menus']<=150000
print(w)
