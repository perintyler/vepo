from replay import Replay,farthest
from footprints import Footprints
from random import Random
from itertools import product,combinations
from functools import cache
from collections import Counter
C=Counter()
rng=Random(106)
def check(r,H,s,trace,g):
    n=len(r)
    f=frozenset(i for i,v in enumerate(s) if v is False)
    u=frozenset(i for i,v in enumerate(s) if v is None)
    @cache
    def opt(t,f,u):
        C['reference']+=1
        best=10**6
        for k in range(min(n if not t else 2,len(u))+1):
            if k>=best:break
            for q in combinations(u,k):
                ud=u.difference(q)
                if not g.viable(f,ud):continue
                if t==len(trace):return k
                e=trace[t]
                best=min(best,k+opt(t+1,f.difference(e),ud.union(e)))
        return best
    goal=opt(0,f,u)
    greedy=farthest(r,H,s,trace)
    a=Replay(r,H,s)
    online=[a.start()]+[a.step(e) for e in trace]
    for plan in [greedy,online]:
        F,U=f,u
        for t,q in enumerate(plan):
            if t:
                e=trace[t-1]
                assert len(q)<=2
                F,U=F.difference(e),U.union(e)
            assert len(q)==len(set(q)) and U.issuperset(q)
            U=U.difference(q)
            assert g.viable(F,U)
    from lifetimes import History
    hist=History(r,H,s,trace)
    exact=hist.optimum(limit=5000,work=C)
    assert sum(map(len,exact))==goal
    b=sum(map(len,greedy))
    d=sum(map(len,online))
    assert goal<=b and goal<=d<=a.work['marked']<=a.work['largest']*a.work['groups']
    assert a.work['groups']<=goal
    if b!=goal:
        if not C['errors']:print('first',r,H,s,trace,goal,greedy,flush=True)
        assert len(set(r))>1
        C['errors']+=1
    C.update(cases=1,opt=goal,greedy=b,online=d,certificates=a.work['groups'])
for n in range(1,4):
    allh=list(combinations(range(n),2))+[(i,) for i in range(n)]
    for m in range(1,1<<len(allh)):
        H=[e for j,e in enumerate(allh) if m>>j&1]
        for r in ([0]*n,list(range(n))):
            g=Footprints(r,H,2)
            for s in product((True,False,None),repeat=n):
                for trace in product(H,repeat=2):
                    check(r,H,s,trace,g)
    print(C,flush=True)
for j in range(2400):
    n=rng.randint(4,7)
    s=rng.choices((False,None,True),weights=(5,4,1),k=n)
    H=rng.sample(list(combinations(range(n),2)),rng.randint(0,n))+[(i,) for i in range(n)]
    r=[0]*n if j%3==0 else [rng.randrange(3) for i in range(n)]
    trace=rng.choices(H,k=6)
    check(r,H,s,trace,Footprints(r,H,2))
    if C['reference']>1800000:break
print(C)
