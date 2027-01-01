from family import *
from test_synthesis import legal
import random
rng=random.Random(5201)
stats=Counter()
for case in range(110):
    n=2+case%6
    terms={m:rng.randrange(-25,26) for m in [1<<i for i in range(n)]}
    rules=[tuple(sorted([-u,v])) for u,v in (rng.sample(range(1,n+1),2) for i in range(rng.randrange(n)))]
    menus={}
    for i in range(0,n,3):
        m=min(n-i,3)
        mask=((1<<m)-1)<<i
        local=[x<<i for x in range(1<<m)]
        obs={x:rng.randrange(2) for x in local if rng.randrange(3)}
        un=[x for x in local if x not in obs]
        allow=set(local)
        for k in range(1<<len(un)):
            stats['completion']+=1
            assert stats['completion']<=100000
            data=obs|{x:(k>>j)&1 for j,x in enumerate(un)}
            if not data[0] and not data[mask]: allow-={x for x in local if data[x]}
        installed=permitted(mask,obs,'largest')
        assert allow==(set(local) if installed is None else installed)
        menus[mask]=installed
    z,_,_,work=compile_menu(n,rules,terms,menus)
    stats.update(work)
    stats['masks']+=1<<n
    assert stats['masks']<=20000 and stats['pairs']<=6000000
    vals=Counter()
    for x in range(1<<n):
        if legal(x,rules) and all(a is None or x&m in a for m,a in menus.items()):
            vals[sum(c for b,c in terms.items() if b&x)]+=1
    assert z.all==sum(vals.values()) and z.poly=={i:v for i,v in vals.items() if i<=min(vals)+32}
print(stats)
