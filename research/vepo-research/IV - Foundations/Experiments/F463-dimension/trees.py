from itertools import product
from functools import cache
units=0
def charge():
    global units
    assert units+1<=750000
    units+=1
@cache
def shapes(n):
    if n==1:return [()]
    out=[]
    for i in range(0,(n-1)//2+1):
        j=n-1-i
        for a in shapes(i) if i else [None]:
            for b in shapes(j):
                if i==j and a>b:continue
                charge()
                out.append((a,b) if a is not None else (b,))
    return out

@cache
def zero(t):
    charge()
    (a,b),(c,d)=[zero(u) for u in t]+[(1,1)]*(2-len(t))
    return b*d,a*d+b*c

from collections import Counter
for n in range(1,14):
    if n==1:continue
    scores=Counter(a+2*b for t in shapes(n-1) for a,b in [zero(t)])
    print(n,sorted(scores.items())[:6], sorted(set(m for m in scores if m**3 < 2**(2*n+3))))
print("units",units)
