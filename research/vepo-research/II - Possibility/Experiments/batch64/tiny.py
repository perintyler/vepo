from diagram import *
from itertools import product,combinations
import random,math
r=random.Random(6401)
w=Counter()
for trial in range(110):
    m=r.randint(1,4)
    paid=[[] for i in range(m)]
    for k in range(r.randint(0,7)): r.choice(paid).append(r.randint(0,2))
    rows=[([0]+[r.randint(0,2) for _ in range(r.randint(0,2))],sorted(z)) for z in paid]
    E=r.randint(0,4)
    V=r.randint(1,math.prod(len(f)+len(q) for f,q in rows)+1)
    ans=solve(rows,E,V,2,Counter())
    tests=[choice for choice in product(range(3),repeat=m) if sum(choice)<=E]
    @cache
    def survives(rem):
        for caps in tests:
            w['assignments']+=1
            assert w['assignments']<=4000000
            if math.prod(sum(p<=c for p in f)+sum(q[j]<=c for s,j in rem if s==i) for i,((f,q),c) in enumerate(zip(rows,caps)))>=V: return True
        return False
    allkeys=[(i,j) for i,(f,q) in enumerate(rows) for j in range(len(q))]
    for h,((opt,buy),count) in enumerate(ans):
        best=10**9
        total=0
        winners=set()
        for mask in range(1<<len(allkeys)):
            chosen=frozenset(x for j,x in enumerate(allkeys) if mask>>j&1)
            for fail in combinations(sorted(chosen),min(h,len(chosen))):
                w['attacks']+=1
                assert w['attacks']<=1500000
                if not survives(chosen-set(fail)): break
            else:
                best=min(best,len(chosen))
                picks=tuple(sum(i==s for s,j in chosen) for i in range(m))
                if all(j<picks[s] for s,j in chosen):
                    total+=1
                    winners.add(picks)
        assert (opt,count)==(best,total) and (not count or buy in winners),(trial,rows,E,V,h,ans,best,total)
    survives.cache_clear()
print('tiny 110',w)
