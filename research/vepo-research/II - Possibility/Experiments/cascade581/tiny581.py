from cas581 import *
from random import Random
r=Random(581)
w=Work()
for test in range(100):
    X=set(range(12))
    E=[(set(r.sample(range(12),r.randint(1,3))),set(r.sample(range(12),r.randint(1,4)))) for j in range(20)]
    Z={0,1,2}
    S=parallel(E,{j:511 for j in Z},{i+3:1<<i for i in range(9)},9,w)
    C=counts(S,X,9,w)
    for i in range(9):
        Y=fire([(H,T-{i+3}) for H,T in E],Z,w)
        assert Y=={j for j in X if S[j]>>i&1} and len(Y)==C[i]
for n in [4,20,100]:
    E=[({0},{1,2,3}),({3},{4}),({1},set(range(5,n+5))),({2},set(range(5,n+5)))]
    X=set(range(n+5))
    assert len(cut(E,{0},X,set(),w,2)[-1][1])==n+2
    assert len(fire([(H,T-{1,2}) for H,T in E],{0},w))==3
print('checks',900,dict(w))
