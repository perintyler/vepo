from joint import *
from itertools import combinations_with_replacement,product,combinations
from random import Random
import ast,math
def check(rows,buy,F):
    points=[]
    for failed in combinations_with_replacement(range(len(buy)),F):
        delta=Counter(failed)
        if any(delta[i]>buy[i] for i in delta): continue
        dp=[1]*21
        for i,row in enumerate(rows):
            caps=[(c,f+max(0,min(buy[i],r)-delta[i])) for c,f,r in row]
            dp=[max(dp[e-c]*x for c,x in caps if c<=e) for e in range(21)]
        points.append((dp[-1],failed))
    assert 0<len(points)<=800
    print(len(points),min(points))
    assert min(points)[0]>=V
data=load()
paths=roster(data)
assert len(set(paths))==len(paths)==len(data)
for q in [85,84,83]:
    buy=ast.literal_eval(Path('attempt.txt' if q==85 else f'{q}.txt').read_text().splitlines()[0])
    assert sum(buy)==q and all(0<=k<=data[p][-1][2] for p,k in zip(paths,buy,strict=True))
    check([data[p] for p in paths],buy,2)
    if q==83: print('allocation',[(p,k) for p,k in zip(paths,buy) if k])
r=Random(7101)
total=0
for trial in range(100):
    n=r.randrange(1,5)
    F=r.randint(0,2)
    E=r.randint(0,5)
    T=r.randint(1,80)
    keys=[(r.randrange(n),r.randint(1,3)) for j in range(r.randrange(1,9))]
    nkeys=len(keys)
    free=[[0]+[r.randint(0,3) for _ in range(r.randint(0,1))] for p in range(n)]
    rows=[[(c,sum(t<=c for t in free[i]),sum(p==i and t<=c for p,t in keys)) for c in range(4)] for i in range(n)]
    Q=r.randint(0,nkeys)
    bought=robust(rows,E,T,Q,F,Counter())
    choices=[t for t in product(range(4),repeat=n) if sum(t)<=E]
    def holds(group):
        global total
        for loss in combinations(sorted(group),min(len(group),F)):
            total+=1
            assert total<=10**6
            ok=group-set(loss)
            def score(caps):
                counts=[sum(t<=c for t in row) for c,row in zip(caps,free)]
                for i in ok:
                    p,t=keys[i]
                    counts[p]+=t<=caps[p]
                return math.prod(counts)
            if max(map(score,choices))<T: return False
        return True
    oracle=any(holds(set(s)) for s in combinations(range(nkeys),Q))
    assert (bought is not None)==oracle,(trial,Q,F,T,E,bought,rows)
    if bought:
        group=set()
        for i,k in enumerate(bought): group.update(sorted((j for j,(p,t) in enumerate(keys) if p==i),key=lambda j:keys[j])[:k])
        assert len(group)<=Q and holds(group)
print('tiny',total)
