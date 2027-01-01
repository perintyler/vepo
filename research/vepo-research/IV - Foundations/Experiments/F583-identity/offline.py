from itertools import product
from fractions import Fraction as F
from team_inspection import inspect

units=sum((1<<(m//2+m))*m*16 for m in (2,4,6))+100000
assert units<=750000
for m in (2,4,6):
    for j in range(-1,m):
        def probe(row):
            return tuple(i==0 if s=="B" else h==j and i==4 for h,s,i in row)
        for S in range(1<<m):
            out=inspect(m,tuple(i for i in range(m) if S>>i&1),probe,budget=11*m)
            assert out.reads==5*m+S.bit_count()+5*m*(j<0 or not (S>>j&1))
            assert bool(out.witness)==(j>=0)
    for d in (F(1,2),F(1,8)):
        maximum=0
        for v in product(range(2),repeat=m//2):
            H=sum(1<<(2*i+x) for i,x in enumerate(v))
            p=[(1+d*(1 if H>>i&1 else -1))/(5*m) for i in range(m)]
            def cost(S):
                return F(S.bit_count(),m)+5*(1-sum(p[i] for i in range(m) if S>>i&1))
            for S in range(1<<m):
                assert cost(S)-cost(H)==d*(S^H).bit_count()/m
                D=1-sum(p[i] for i in range(m) if S>>i&1)
                q=F(1,5*m-S.bit_count())
                for i in range(m):
                    if S>>i&1:continue
                    r=p[i]/D
                    chi=(r-q)**2/q/(1-q)
                    maximum=max(maximum,chi*m/d**2)
        print(m,d,"normalized chi bound",maximum)
        assert maximum<=2
print("units",units)
