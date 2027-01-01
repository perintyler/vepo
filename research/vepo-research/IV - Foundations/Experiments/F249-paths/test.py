from itertools import permutations,combinations
from random import Random
from functools import lru_cache
from collections import Counter
rng=Random(249)
cost=0
def tick(n=1):
    global cost
    assert cost+n<=650000
    cost+=n
def inv(w,z):
    return sum(z.index(x)>z.index(y) for x,y in combinations(w,2))
def swap(w,i):return w[:i]+(w[i+1],w[i])+w[i+2:]
def distance(safe,s):
    dist={s:0}
    todo=[s]
    for w in todo:
        for i in range(len(s)-1):
            v=swap(w,i)
            if v in safe and v not in dist:
                dist[v]=dist[w]+1
                todo.append(v)
    return dist

def test(m,h,trials):
    orders=[w for w in permutations(range(m+h)) if [x for x in w if x>=m]==list(range(m,m+h))]
    patterns=[(g,x,y,s) for g in range(h+1) for x,y in combinations(range(m),2) for s in range(4)]
    masks={}
    for w in orders:
        seen=set()
        g=0
        bad=0
        for i in range(len(w)+1):
            for j,(t,x,y,s) in enumerate(patterns):
                if g==t and 2*(x in seen)+(y in seen)==s:bad|=1<<j
            if i<len(w):
                if w[i]<m:seen.add(w[i])
                else:g+=1
        masks[w]=bad
    stats=Counter()
    for _ in range(trials):
        tick(len(orders))
        basis=rng.choice(orders)
        possible=[i for i in range(len(patterns)) if not masks[basis]>>i&1]
        rules=sum(1<<i for i in rng.sample(possible,rng.randrange(1,min(14,len(possible))+1)))
        safe={w for w in orders if not masks[w]&rules}
        for target in rng.sample(sorted(safe),min(3,len(safe))):
            dist=distance(safe,target)
            @lru_cache(None)
            def canon(w):
                best=10**6
                different=False
                for x in range(m):
                    i=w.index(x)
                    d=sum(y>=m for y in target[:target.index(x)])-sum(y>=m for y in w[:i])
                    if not d:continue
                    different=True
                    delta=1 if d>0 else -1
                    j=i
                    v=w
                    while True:
                        done=v[j+delta]>=m
                        v=swap(v,min(j,j+delta))
                        j+=delta
                        if v not in safe:break
                        if done:
                            best=min(best,abs(i-j)+canon(v))
                            break
                return best if different else inv(w,target)
            for s in sorted(safe):
                tick()
                actual=dist.get(s,10**6)
                assert actual==canon(s)
                if s not in dist:stats['outside']+=1
                else:
                    d=inv(s,target)
                    assert d<=actual<=m*d
                    stats['detour' if d<actual else 'direct']+=1
            canon.cache_clear()
    print(m,h,sorted(stats.items()))

for m,h,trials in [(2,3,75),(3,1,120),(3,2,110),(3,3,90),(4,1,90),(4,2,60),(4,3,25)]:
    test(m,h,trials)

for p,q in ((1,1),(1,2),(2,2),(2,3),(3,3)):
    n=p+q
    tick(__import__('math').factorial(n+2))
    safe=set()
    for w in permutations(range(n+2)):
        t=w.index(n)
        b=w.index(n+1)
        if all(t<max(b,w.index(i)) for i in range(p)) and all(t>min(b,w.index(i)) for i in range(p,n)):safe.add(w)
    s=tuple(range(n+2))
    z=(n+1,n,*range(n))
    price=distance(safe,s)[z]
    print(p,q,len(safe),inv(s,z),price)
    assert price==inv(s,z)+2*p*q
s=tuple('xytuv')
z=tuple('uvtxy')
safe={w for w in permutations(s) if w.index('t')<max(w.index('x'),w.index('u')) and w.index('t')>min(w.index('y'),w.index('v'))}
tick(120)
assert distance(safe,s)[z]==10
print('cost',cost)
