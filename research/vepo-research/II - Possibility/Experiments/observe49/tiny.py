from z import *
from count import Solver,order,reduce,idx,scope
from test_synthesis import legal
import random
rng=random.Random(4901)
w=Counter()
for case in range(100):
    n=case%7+2
    rules=[]
    for _ in range(rng.randrange(n*2)):
        a,b,*tail=rng.sample(range(1,n+1),min(n,rng.choice([2,3])))
        rules.append(tuple(sorted([-a,b]+[x*rng.choice([-1,1]) for x in tail])))
    rep,dag,members,simple=reduce(n,rules,Counter())
    terms=Counter()
    raw=[(rng.sample(range(1,n+1),rng.randrange(min(n,3)+1)),rng.randrange(-50,51)) for _ in range(n+1)]
    for vs,x in raw:
        r=set(rep[v] for v in vs)
        terms[sum(idx(v) for v in r if not any(v in dag[u] for u in r))]+=x
    seq,_=order(members,list(terms)+list(map(scope,simple)))
    root=Solver().solve(members,simple,terms,seq)
    post=postorder(root)
    mask=rng.randrange(1<<n)
    delta={1<<i:rng.randrange(-20,21) for i in range(n)}
    costs={}
    w['masks']+=1<<n
    assert w['masks']<=30000
    for x in range(1<<n):
        if legal(x,rules):
            s=sum(c for vs,c in raw if all(x&idx(v) for v in vs))-min(root.poly)
            costs[x&mask]=min(s,costs.get(x&mask,s))
    z=Z(w)
    a=z.project(post,mask)
    (allcount,out),tab=z.spectrum(a,delta)
    assert allcount==len(costs)
    for c in range(33):
        ms={m for m,v in costs.items() if v==c}
        if not ms:
            assert c not in out
            continue
        cnt,y,o,i=out[c]
        assert cnt==len(ms)
        assert ms=={z.read(a,tab,c,j) for j in range(cnt)}
        assert y==sum(d for m in ms for b,d in delta.items() if m&b)
        union=0
        both=-1
        for m in ms: union|=m; both&=m
        assert (o,i)==(union,both)
print(w)
for grouped,n in [(False,9),(True,9),(False,12)]:
    z=Z(Counter(),20000)
    a=(0,0)
    for i in range(n):
        mask=(3<<(2*i)) if grouped else (1<<i)|(1<<(i+n))
        b=z.combine((0,0),z.leaf(mask),False)
        a=z.combine(a,b,True)
    print(grouped,n,z.spectrum(a[0],{})[0][0],len(z.nodes),z.work)
