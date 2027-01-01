from collections import Counter,defaultdict
from itertools import product,combinations_with_replacement
from functools import lru_cache

def plan(xs,initial):
    k=len(initial)
    h=Counter(x for x in initial if x>=0)
    tick={x:v for x,v in h.items()}
    keep=[]
    bypass=Counter()
    for t,x in enumerate(xs):
        old=max(0,tick.get(x,0)-t)
        if old==k:
            bypass[x]+=1
            tick[x]=t+1+k
        else:
            tick[x]=t+2+old
            keep.append((t,x))
    future=defaultdict(list)
    for j in range(len(keep)-1,-1,-1):
        x=keep[j][1]
        level=1
        if future[x]:
            i,u=future[x][-1]
            level+=max(0,u-(i-j-1))
        future[x].append((j,level))
    views=list(initial)
    counts=Counter(views)
    result=[None]*len(xs)
    for j,(t,x) in enumerate(keep):
        pos,need=future[x].pop()
        assert j==pos and counts[x]+need<=k
        chosen=None
        for slot,c in enumerate(views):
            if x==c:continue
            chosen=slot
            if future[c]:
                i,level=future[c][-1]
                if counts[c]+level-(i-j-1)>k:break
        assert chosen is not None
        counts[views[chosen]]-=1
        views[chosen]=x
        counts[x]+=1
        result[t]=chosen
    return result,bypass
@lru_cache(None)
def optimum(xs,initial):
    if not xs:return (0,0,0)
    x=xs[0]
    sub=optimum(xs[1:],initial)
    best=[v+(i==x) for i,v in enumerate(sub)]
    for j,c in enumerate(initial):
        if c==x:continue
        nxt=tuple(sorted(initial[:j]+(x,)+initial[j+1:]))
        alt=optimum(xs[1:],nxt)
        best=[min(u,v) for u,v in zip(best,alt)]
    return tuple(best)

def dual(xs,initial,c):
    k=len(initial)
    score=[0]
    for j in range(1,len(xs)+1):
        a=score[-1]
        excess=0
        for i in reversed(range(j)):
            excess+=1 if xs[i]==c else -1
            a=max(a,score[i]+excess-k+(initial.count(c) if i==0 else 0))
        score.append(a)
    return score[-1]

def verify(xs,initial):
    slots,bypass=plan(xs,initial)
    v=list(initial)
    paid=Counter()
    for x,j in zip(xs,slots,strict=True):
        if j is None:paid[x]+=1
        else:
            assert v[j]!=x
            v[j]=x
    opt=optimum(xs,initial)
    assert paid==bypass
    assert tuple(paid[i] for i in range(3))==opt
    assert tuple(dual(xs,initial,c) for c in range(3))==opt
    return sum(opt),len(paid)
calls=0
for k in range(4):
    c=f=g=0
    for views in combinations_with_replacement(range(-1,3),k):
        for n in range(8):
            for xs in product(range(3),repeat=n):
                x,y=verify(xs,views)
                c+=1;f+=x;g+=y
    print('K',k,'cases',c,'fallbacks',f,'identities',g)
    calls+=c
for tail in (0,1):
    xs=(0,0,1,2,tail,tail)
    print('offline',xs,plan(xs,(-1,-1)))
print('calls',calls,'states',optimum.cache_info().currsize)
assert calls<200000 and optimum.cache_info().currsize<3000000

