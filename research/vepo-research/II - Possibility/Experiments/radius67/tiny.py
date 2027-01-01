from calibrate import *
from random import Random
from itertools import product
r=Random(6701)
w=Counter()
for trial in range(145):
    n=r.randint(2,8)
    members={1<<i:1<<i for i in range(n)}
    owner={1<<i:r.randrange(3) for i in range(n)}
    rules=[]
    for _ in range(r.randrange(1,10)):
        c=r.sample(range(1,n+1),r.randint(2,min(n,3)))
        c[0]=-c[0]
        rules.append(tuple(c))
    terms={r.randrange(1<<n):r.randint(-15,15) for _ in range(n+2)}
    low,data,decode,meta,stat=observations(members,rules,terms,rules)
    def legal(x):
        return all(any(bool(x&idx(abs(v)))==(v>0) for v in c) for c in rules)
    cost={x:sum(v for m,v in terms.items() if x&m==m) for x in range(1<<n) if legal(x)}
    assert min(cost.values())==low
    w['masks']+=1<<n
    for part,c in zip(data,rules):
        for subset,(v,p,x) in part.items():
            w['queries']+=1
            def hit(m):
                return all((not (subset>>j&1)) or bool(m&idx(abs(b)))==(b<0) for j,b in enumerate(c))
            assert min((q for m,q in cost.items() if hit(m)),default=INF)==v
            if v!=INF:
                k=decode((v,p,x))
                assert cost[k]==v and hit(k)
    best=INF
    projections=[]
    for p in set(owner.values()):
        mask=sum(i for i in owner if owner[i]==p)
        seen=defaultdict(lambda:INF)
        for x,z in cost.items(): seen[x&mask]=min(seen[x&mask],z-low)
        projections.append(seen.items())
    for row in product(*projections):
        w['mix']+=1
        if not legal(sum(k for k,z in row)): best=min(best,max(z for k,z in row))
    assert onset(rules,owner,low,data)[0]==best
    assert w['masks']<=10**5 and w['mix']<=2*10**6
print('tiny',w)
