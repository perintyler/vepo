from induced808 import *
from random import Random
rng=Random(807)
for m in range(9):
    for _ in range(50):
        ids=list(range(m))
        eqs=[({i:rng.choice([-1,1]) for i in ids if rng.random()<.5},rng.randrange(-2,3)) for _ in range(rng.randrange(5))]
        cs=[(i,rng.randrange(2),j,rng.randrange(2)) for i in ids for j in ids if i<j and rng.random()<.3]
        a=b=c=0
        for bits in product([0,1],repeat=m):
            ok=all(sum(bits[i]*v for i,v in co.items())==t for co,t in eqs)
            a+=ok
            if any(bits[i]==s and bits[j]==t for i,s,j,t in cs):continue
            b+=1;c+=ok
        assert solve(ids,eqs,cs,Budget())==(b,c)
        assert solve(ids,eqs,aliases(eqs),Budget())[1]==a
assert solve([0,1,2],[],[],Budget())==(8,8)
assert solve([], [({},1)],[],Budget())==(1,0)
ids=list(range(150))
cs=[(i,1,j,1) for i in ids for j in ids if i<j]
assert solve(ids,[({i:1 for i in ids},1)],cs,Budget())==(151,150)
cs=[(0,1,j,1) for j in ids[1:]]
w=Budget()
assert solve(ids,[({i:1 for i in ids},70)],cs,w)==(2**149+1,comb(149,70))
print(dict(w))
print('450 random, parity relaxation, contradiction and 150-clique passed')
