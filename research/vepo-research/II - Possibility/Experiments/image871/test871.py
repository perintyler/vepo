from image871 import *
from random import Random
rng=Random(871)
w=Budget()
W={i:1 for i in range(1,5)}
local=[({1},{2},set()),({2},{1},set())]
for k in (1,2):
    d,S,t=build([1,2],local,W,k,w)
    assert d.match(S[-1],{1,2})==(k==2)
d=Diagram([1,2,3],[4],W,2,w)
root=d.cube({0:False,2:False,3:True})
assert d.count(d.up(root,1))==6 and not d.match(d.up(root,2),{1,2})
for _ in range(250):
    W={i:rng.randint(1,4) for i in range(1,7)}
    k=rng.randrange(1,7)
    local=[]
    for j in range(8):
        a,b,c,e=rng.sample(sorted(W),4)
        local.append(({a,b} if rng.randrange(2) else {a},{c,e} if rng.randrange(2) else {c},
                      {i for i in (7,8) if rng.randrange(3)==0}))
    d,S,t=build(sorted(W),local,W,k,w)
    assert compare(sorted(W),local,W,k,d,S,w)
    d.check(list(d.exclusions(S[-1],t)),t,S[-1])
print(w)
