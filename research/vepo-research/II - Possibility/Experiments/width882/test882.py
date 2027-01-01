from width882 import *
from random import Random
rng=Random(882)
w=Budget()
for _ in range(35):
    W={i:rng.randrange(1,4) for i in range(1,8)}
    local=[]
    for j in range(6):
        i,b,c=rng.sample(sorted(W),3)
        local.append(({i},{b,c},{8} if j%2 else {9}))
    prev=None
    for tag,seq,width in orders(sorted(W),[8,9],local,w):
        out={}
        dd=attempt(seq,local,W,3,out)
        assert 'unknown' not in out
        truth=[dd.match(dd.layers[-1],{i for i in range(1,10) if mask>>(i-1)&1}) for mask in range(512)]
        assert sum(truth)==out['layers'][-1][0] and (prev is None or prev==truth)
        prev=truth
print(w)
