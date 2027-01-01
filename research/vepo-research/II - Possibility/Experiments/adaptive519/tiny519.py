from adaptive519 import *
from random import Random
from itertools import product
rng=Random(519)
W=list(map(bytes,product(b'abc',repeat=3)))
w=Work()
cases=0
for _ in range(150):
    keys=set(rng.sample(W,rng.randrange(1,7)))
    v={s:{0:6,1:rng.randrange(-2,3),2:rng.randrange(-2,3),4:rng.randrange(-2,3)} for s in rng.sample(W,9)}
    m,=models([],keys,v,w)
    cubes=[(0,2),(1,6)]
    f,F=costs(m,m.table.fixed,v,cubes,w)
    allcost=Counter()
    optimum=0
    def brute(q,K,J):
        if not K or not J:return 0
        return sum(q.values())+min(sum(brute({s:y for s,y in q.items() if s[j]==x},[s for s in K if s[j]==x],J-{j}) for x in b'abc') for j in J)
    for on,free in cubes:
        for u in subsets(free):
            x=on|u
            q={s:sum(y for i,y in r.items() if not i or i&x) for s,r in v.items()}
            a=brute(q,keys,{0,1,2})
            assert a==min(sum(y for i,y in zip(f.cols,z) if not i or i&x) for z in F)
            allcost.update(q)
            optimum+=a
            cases+=1
    assert optimum==f.integrate(F) and brute(allcost,keys,{0,1,2})==min(map(f.value,F))
f=Front([(0,1)],{1},w)
F=f.prune([(0,4),(4,-4),(1,0)])
assert f.integrate(F)==0 and min(map(f.value,F))==2
f=Front([(0,127)],set(bits(127)),w)
F=f.prune([(x.bit_count(),*(1-2*((x>>i)&1) for i in range(7))) for x in range(128)])
assert len(F)==128 and f.integrate(F)==0
print(cases,'masks and 128 exposed forms')
