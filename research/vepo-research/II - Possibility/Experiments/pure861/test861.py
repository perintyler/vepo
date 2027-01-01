from pure861 import *
from origins860 import compute
from itertools import product
from random import Random
rng=Random(861)
def check(A,H,K):
    try:rows,V,h,cost=prepare(A,H,K,Budget())
    except Infeasible:
        assert not compute(A,H,K,Budget())
        return
    s,left=peel(rows,h,Budget())
    hist=compute(A,H,K,Budget())
    if not left and all(abs(i)<=1 for i in cost.values()):
        for m in hist:assert m.bit_count()==m.bit_length()-(m&-m).bit_length()+1
        return True
    return False
def row():return tuple(rng.choice([1,2,3,4,-1,-2,-3,-4]) for _ in range(rng.randint(1,4)))
hits=0
for _ in range(400):
    hits+=int(bool(check({i:rng.choice([True,False]) for i in range(1,5)},{row() for i in range(4)},[(0,row(),1) for i in range(rng.randrange(5))])))
A=dict.fromkeys([1,2,3],False)
parity={tuple(-i if b else i for i,b in zip(A,t)) for t in product([0,1],repeat=3) if sum(t)%2}
assert not check(A,parity,[])
assert compute(A,parity,[],Budget())=={5:1}
assert check(A,{(1,2),(-1,-2)},[])
assert not check(A,{(1,-2),(-1,2)},[])
print(hits)
