from guarded import *
from test_synthesis import legal
import random
rng=random.Random(5301)
counts=Counter()
for test in range(100):
    n=2+test%7
    pivot=rng.randrange(1<<n)
    rules=[]
    for i in range(2*n):
        a,b,*tail=rng.sample(range(1,n+1),min(n,rng.choice([2,3])))
        c=tuple(sorted([-a,b]+[x*rng.choice([-1,1]) for x in tail]))
        if legal(pivot,[c]): rules.append(c)
    menus={}
    for i in range(0,n,4):
        m=min(4,n-i)
        mask=((1<<m)-1)<<i
        menus[mask]={k<<i for k in range(1<<m) if rng.randrange(4)==0}|{pivot&mask}
    terms={i:rng.randint(-30,20) for i in [rng.randrange(1<<n) for _ in range(n)]}
    r,_,_,stats=compile_menu(n,rules,terms,menus)
    counts.update(stats)
    counts['vectors']+=1<<n
    assert counts['vectors']<=20000
    vals=Counter()
    for k in range(1<<n):
        if legal(k,rules) and all(k&m in a for m,a in menus.items()):
            vals[sum(c for key,c in terms.items() if k&key==key)]+=1
    assert sum(vals.values())==r.all and r.poly=={v:c for v,c in vals.items() if v<=min(vals)+32}
print(counts)
