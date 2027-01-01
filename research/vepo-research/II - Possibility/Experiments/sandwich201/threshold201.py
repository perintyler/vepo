from cost201 import *
from fractions import Fraction
last=None
for n in range(1,129):
    v,count,x,y,g=solve(n,2)
    tier=0 if v==count else 2 if v==2*count else 1
    if tier!=last or n in (8,16,32,64,128):
        print(n,tier,Fraction(v,count),v/count,x,y,g/count,flush=True)
    last=tier
for n,m in ((128,3),(256,3),(512,4),(1024,5),(2048,6),(2048,16)):
    v,count=large(n,m)
    print(n,m,v/count,'saturates',v>=m*count,flush=True)
print(W)
