from itertools import combinations
from fractions import Fraction as F
from math import comb as C
code=open("verify.py").read().split("used=0")[0]
exec(code)
used=0
for m in (6,8):
    subsets=list(map(frozenset,combinations(range(m),m//2)))
    reps=[s for s in subsets if 0 in s]
    full=frozenset(range(m))
    chosen=set(reps[:len(reps)//2])
    table=[(s,int(s in chosen or full-s in chosen)) for s in subsets]
    for side in (0,1):
        worst=0
        for a in range(4):
            b=3-a
            j0=a if side else b
            base=sum(2*hyp(2*m,m,m,j)*one(m,j,j0,3-j0) for j in range(m//2+1,m+1))
            for special in range(min(2,a+1)):
                for T in combinations(range(m),b):
                    assert used+len(table)<=65000
                    used+=len(table)
                    # Signal names first half when first special inclusion equals second sign.
                    risk=0
                    for B,sg in table:
                        h=sg if side else 1-sg
                        risk+=hyp(m-1,m//2-h,a-special,1-len(B.intersection(T))-special*h)
                    risk=base+hyp(2*m,m,m,m//2)*risk/len(table)
                    worst=max(worst,risk)
        print(m,side,worst,F(m,2*m-1),worst<=F(m,2*m-1))
print('charged',used)
