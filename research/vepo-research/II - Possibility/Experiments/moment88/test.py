from moment import *
from random import Random
rng=Random(8801)
trials=0
for n in range(1,9):
    for rep in range(40):
        count=rng.randint(2,12)
        m=[rng.randrange(1<<n) for _ in range(count)]
        g=[[(rng.randrange(count),rng.choice([0]+[s*b.bit_length() for b in bits(mask) for s in [-1,1]])) for _ in range(rng.randrange(6))] for mask in m]
        r=rng.randrange(count)
        d=Manager(n)
        f=d.reach(r,g,m)
        traces=set()
        for x in range(1<<n):
            b=direct(x,r,g,m)
            assert b==d.value(x,f)
            traces.add((b,b&x))
            trials+=1
        assert d.count(f)==len(traces)<<n
print('endpoint checks',trials)
for k in range(1,11):
    m=[(1<<k)-1]+[1<<(k+i) for i in range(k)]
    for shared in [False,True]:
        g=[[(i+1,1 if shared else i+1) for i in range(k)]]+[[]]*k
        d=Manager(2*k)
        f=d.reach(0,g,m)
        assert (d.count(f)>>d.n)==((1<<k)*(1+(1<<k))//2 if shared else 3**k)
print('shared gate passed')
