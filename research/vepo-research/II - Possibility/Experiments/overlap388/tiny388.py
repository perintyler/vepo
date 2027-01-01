from overlap388 import *
from random import Random
r=Random(388);t=0
assert invert({0:1,15:1},[3,12],Work())[0]==[2,0,0,2]
for j in range(100):
    k=j%6+1
    M={x:r.randint(1,5)for x in range(1<<k)}
    H=[r.randint(1,(1<<k)-1) for _ in range(1+j%7)]
    p,z,_=invert(M,H,Work())
    oracle=Counter()
    for x,a in M.items():
        for y,b in M.items():
            t+=1
            oracle[sum(1<<i for i,h in enumerate(H)if (x^y)&h==h)]+=a*b
    assert all(n==oracle[i]for i,n in enumerate(p))
print("oracle",t)
