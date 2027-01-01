from functools import lru_cache
from itertools import product,combinations_with_replacement
from collections import Counter
def assign(xs,F):
    k=len(F)
    mates={}
    def extend(j,seen):
        x=xs[j]
        for i in range(k+j):
            if i in seen:continue
            if (F[i]>>x&1 if i<k else xs[i-k]==x):continue
            seen.add(i)
            if i not in mates or extend(mates[i],seen):
                mates[i]=j
                return True
        return False
    for j in range(len(xs)):
        if not extend(j,set()):return None
    pred={j:i for i,j in mates.items()}
    ids=[]
    for j in range(len(xs)):
        v=pred[j]
        ids.append(v if v<k else ids[v-k])
    return ids
@lru_cache(None)
def seats(xs,F):
    return tuple(min(sum((m&D)!=D for m in F)+sum(not (1<<x&D) for x in xs)
              for D in range(1,8) if D>>c&1) for c in range(3))
@lru_cache(None)
def opt(xs,F):
    if not xs:return (0,0,0)
    x=xs[0]
    best=[v+(i==x) for i,v in enumerate(opt(xs[1:],F))]
    for j,m in enumerate(F):
        if not m>>x&1:
            alt=opt(xs[1:],tuple(sorted(F[:j]+(1<<x,)+F[j+1:])))
            best=[min(u,v) for u,v in zip(best,alt)]
    return tuple(best)
@lru_cache(None)
def feasible(xs,F):
    return assign(xs,F) is not None
def solve(xs,F):
    q=seats((),F)
    slack=list(q)
    keep=()
    pay=[0]*3
    for i,x in enumerate(xs):
        old=q
        q=seats(xs[:i+1],F)
        accept=slack[x]>0
        assert accept==feasible(keep+(x,),F)
        if not accept:
            assert old==q and all(slack[c]==q[c] for c in range(3) if c!=x)
            pay[x]+=1
        else:keep+=(x,)
        for c in range(3):
            slack[c]=max(0,slack[c]-1) if c==x else min(q[c],slack[c]+1)
        assert q==seats(keep,F)
    return tuple(pay),keep
def bound(xs,F):
    u=[(0,0,0)]
    for j in range(1,len(xs)+1):
        val=list(u[-1])
        ex=[0,0,0]
        for i in reversed(range(j)):
            q=seats(xs[:i],F)
            for c in range(3):
                ex[c]+=1 if xs[i]==c else -1
                val[c]=max(val[c],u[i][c]+ex[c]-q[c])
        u.append(tuple(val))
    return u[-1]
def test(xs,F):
    pay,keep=solve(xs,F)
    assert pay==opt(xs,F)==bound(xs,F),(xs,F,pay,opt(xs,F),bound(xs,F))
    assert feasible(xs,F)==(not any(pay))
    order=assign(keep,F)
    v=list(F)
    for x,z in zip(keep,order,strict=True):
        assert not v[z]>>x&1
        v[z]=1<<x
    return sum(pay)
for k in range(4):
    count=cost=0
    for F in combinations_with_replacement(range(8),k):
        for n in range(7):
            for xs in product(range(3),repeat=n):
                cost+=test(xs,F)
                count+=1
    print(k,count,cost,flush=True)
print('states',*[z.cache_info().currsize for z in (seats,feasible,opt)])
assert sum(z.cache_info().currsize for z in (seats,feasible,opt))<3000000
print('activation',(0,0,1,0,0),(0,0,1),solve((0,0,1,0,0),(0,0,1)))
