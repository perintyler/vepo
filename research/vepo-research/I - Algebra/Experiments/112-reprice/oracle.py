from collections import Counter
from itertools import product,combinations
from random import Random
from reprice import share,compile_price
from surgery import Index
from choose import Choices
C=Counter()
def parts(n):
    if n==0:yield ();return
    for p in parts(n-1):
        for i in range(max(p,default=-1)+2):yield p+(i,)
for n in range(5):
    words=list(parts(n))
    pairs=list(combinations(range(n),2))
    def le(p,q):
        return all(p[i]!=p[j] or q[i]==q[j] for i,j in pairs)
    def chains(p):
        yield ()
        for q in words:
            if p!=q and le(p,q):
                for t in chains(q):yield (q,)+t
    def build(chain):
        loc=list(range(n))
        edges=[]
        for k,p in enumerate(chain):
            for i,j in pairs:
                if p[i]==p[j] and loc[i]!=loc[j]:
                    edges.append((i,j,k))
                    loc=[loc[i] if a==loc[j] else a for a in loc]
        idx=Index(n,tuple(range(len(chain))),tuple(edges),None)
        answers=[next((k for k,p in enumerate(chain) if not le(p,v)),None) for v in words]
        valid=set()
        for mask in range(1<<len(pairs)):
            table={}
            for word,ans in zip(words,answers):
                row=tuple(word[i]==word[j] for k,(i,j) in enumerate(pairs) if (mask>>k)&1)
                if table.setdefault(row,ans)!=ans:break
            else:valid.add(mask)
        return idx,answers,valid
    instances=list(map(build,chains(tuple(range(n)))))
    print(n,len(instances))
    for (x,a,u),(y,b,v) in product(instances,repeat=2):
        z=share(x,y)
        assert len(z.probes)==min(map(int.bit_count,u&v))
        for w,left,right in zip(words,a,b):
            assert z.answers(lambda i,j:w[i]==w[j])==(left,right)
        C.update(pairs=1,words=len(words),subsets=1<<len(pairs))
        if len(z.probes)<len({(i,j) for i,j,k in x.edges+y.edges}):C.update(improved=1)
print(C,flush=True)
rng=Random(112)
for _ in range(500):
    n=rng.randint(1,6)
    g=Choices()
    lo=rng.randint(0,n)
    hi=rng.randint(lo,n)
    root=g.weight(range(n),lo,hi)
    costs={i:rng.randint(-3,3) for i in range(n)}
    name=rng.randrange(n)
    def stage():
        return (rng.randrange(n),rng.randrange(3),rng.randrange(3))
    p=[stage() for _ in range(rng.randrange(1,7))]
    q=p[::-1] if rng.randrange(2) else [stage() for _ in p]
    s=sum(a+b for i,a,b in p+q)
    labels=[rng.randrange(7) for _ in range(s)]
    ids=list(dict.fromkeys(labels))
    storage=[ids.index(j) for j in labels]
    raw=[rng.randrange(3) for _ in ids]
    h=compile_price(p,q,g,root,costs,name,storage=storage)
    ans=h.graph.answers(lambda i,j:raw[i]==raw[j])
    bad=[]
    for mask in range(1<<n):
        if not lo<=mask.bit_count()<=hi:continue
        read=iter(raw[i] for i in storage)
        def emit(plan):
            out=[]
            for i,a,b in plan:
                arms=[[next(read) for _ in range(v)] for v in (a,b)]
                out+=arms[(mask>>i)&1]
            return out
        if emit(p)!=emit(q):
            bad.append((mask,{i for i in costs if (mask>>i)&1}))
    seen=set()
    for price in range(-20,21):
        expected=min(((sum(price if i==name else costs[i] for i in t),m,t) for m,t in bad),default=None)
        assert h.lookup(ans,price)==(None if expected is None else (expected[0],expected[2]))
        if expected:seen.add(expected[1])
        C.update(prices=1)
    C.update(layouts=1,two=len(seen)==2,equal=not seen)
print(C)
