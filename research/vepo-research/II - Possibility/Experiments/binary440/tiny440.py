from binary440 import *
from random import Random
r=Random(440)
V=[]
U=[]
for _ in range(36):
    p=[(r.randint(1,50),r.randint(1,50)) for j in range(8)]
    V.append(hull(p))
    U.append(hull(p+[(r.randint(1,50),r.randint(1,50)) for j in range(8)]))
end,best,custom=classify(V,U)
for i in range(1,16):
    for j in [0,16]:
        assert custom[i,j]<=best[i,j][0]<=end[i,j]
        for t in range(min(i,j)*4,max(i,j)*4+1):
            for f,g in zip(V,U):
                v=f[0 if not j else -1]
                assert v[0]*(64-t)+v[1]*t-evaluate(g,64-t,t)<=64*end[i,j]
print("ok")
