from shared import shared,waves
from math import isqrt
ops=0
for n in (4,8,16,32,64,128,256,512,1024,2048):
    assert ops+n*8<=55000
    ops+=n*8
    g=tuple(n//2+1+i//2 for i in range(n))
    sumf=0
    for i,x in enumerate(g):
        other=x+1 if i%2 else x-1
        assert (i==0 or g[i-1]<=other) and (i==n-1 or g[i+1]>=other)
        sumf+=min(x,other)
    assert 4*sumf==3*n*n
    vals=[sumf,*shared(g),waves(g,3),waves((n+1,)*n,2)]
    print(n,[round(x/n**2,5) for x in vals],ops)
