from merge import *
from random import Random
from itertools import product,combinations
rng=Random(7301)
t=0
w=Counter()
for _ in range(100):
    n=rng.randint(1,4)
    E=4
    q=rng.randrange(6)
    keys=[(rng.randrange(n),rng.randrange(1,5)) for i in range(rng.randint(1,7))]
    menus=[[(c,1,sum(p==i and d<=c for p,d in keys)) for c in range(5)] for i in range(n)]
    scenarios=[(rng.randrange(3),((rng.randint(1,E),rng.randint(1,10)),(0,1))) for _ in range(3)]
    scenarios=[(f,z[:1]) for f,z in scenarios]
    init=tuple(tuple(z for f,z in scenarios if f==k) for k in range(3))
    ans=robust(menus,E,10,q,2,w,init=init)
    caps=[z for z in product(range(5),repeat=n) if sum(z)<=E]
    def valid(buy):
        global t
        for f,((e,v),) in scenarios:
            for loss in combinations(buy,min(f,len(buy))):
                left=set(buy)-set(loss)
                for z in caps:
                    if sum(z)>e:continue
                    t+=1
                    assert t<2000000
                    val=1
                    for i,c in enumerate(z):
                        val*=1+sum(keys[k][0]==i and keys[k][1]<=c for k in left)
                    if val>=v:break
                else:return False
        return True
    possible=any(valid(g) for g in combinations(range(len(keys)),min(q,len(keys))))
    assert (ans is not None)==possible
print(t,w)
