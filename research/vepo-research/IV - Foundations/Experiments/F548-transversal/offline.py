from itertools import combinations,product
from math import factorial
def layouts(U,b):
    if not U:
        yield ()
        return
    for J in combinations(U[1:],b-1):
        q=sum(1<<i for i in (U[0],)+J)
        for p in layouts(tuple(i for i in U[1:] if i not in J),b):
            yield (q,)+p
def support(L,I):
    return sum((((1<<L)-(1<<i))|(((2<<i)-1)<<L))<<(2*L*h)
               for h,i in enumerate(I))
def count(d,L,b):
    m=2*d*L//b
    return factorial(2*d*L)//(factorial(b)**m*factorial(m))
cases=[(2,3,3),(1,6,3),(1,4,2),(3,2,2)]
# count multipage tests as a unit for each threshold tuple
units=sum(count(d,L,b)*(1+L**d) for d,L,b in cases)
assert units<=750000
for d,L,b in cases:
    supports=[support(L,I) for I in product(range(L),repeat=d)]
    hist={}
    for p in layouts(tuple(range(2*d*L)),b):
        w=max(sum(bool(S&q) for q in p) for S in supports)
        hist[w]=hist.get(w,0)+1
    assert sum(hist.values())==count(d,L,b) and min(hist)==d*(1+L//b)
    print(d,L,b,sorted(hist.items()))
print("units",units)
