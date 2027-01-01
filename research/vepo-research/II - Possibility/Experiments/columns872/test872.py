from columns872 import *
from random import Random
rng=Random(872)
local=[({1},{2},set()),({2},{1},set())]
for k,n in [(1,1),(2,2)]:
    assert len(list(sparse([1,2],local,{1:1,2:1},k,Budget())))==n
for _ in range(100):
    W={i:rng.randint(1,4) for i in range(1,7)}
    local=[]
    for j in range(7):
        a,b,c=rng.sample(sorted(W),3)
        local.append(({a,b} if j%2 else {a},{c},{7} if j%3 else {8}))
    test(sorted(W),local,W,rng.randint(1,6),{})
print('ok')
