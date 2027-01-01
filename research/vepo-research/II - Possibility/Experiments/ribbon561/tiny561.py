from ribbon561 import *
from random import Random
rng=Random(561)
valid=0
skip=0
for i in range(1000):
    cap=rng.randrange(30)
    P=rng.randint(1,9)
    L=[(rng.randint(-5,20),rng.randint(0,50),j) for j in range(rng.randint(1,60))]
    T={}
    for h,v,j in L:
        if v>cap:continue
        if h not in T or v<T[h][0]:T[h]=(v,1,j)
        elif v==T[h][0]:T[h]=(v,T[h][1]+1,min(j,T[h][2]))
    for B,v,n,j,h in certify(T,cap,P,20):
        opts=[u-x*P for x,u,_ in L if x<=B]
        assert v==min(opts) and n==opts.count(v)
        assert L[j][0]==h<=B and L[j][1]-P*h==v
        valid+=1
    skip+=21-len(list(certify(T,cap,P,20)))
assert list(certify({0:(0,1,0)},0,1,2))==[(0,0,1,0,0)]
print(valid,skip)
