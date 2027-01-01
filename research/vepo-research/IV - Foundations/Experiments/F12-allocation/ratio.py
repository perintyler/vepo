from itertools import product
from functools import cache
from fractions import Fraction as F
from math import floor

@cache
def counts(sizes,q,r,tail):
    if not sizes or q+r==0: return 0
    return max(min(sizes[0],((1<<s)-1)*(1<<tail)+(1<<t)-1)
               +counts(sizes[1:],q-s,r-t,tail)
               for s in range(q+1) for t in range(r+1))

def best(a):
    b=len(a)
    return max(counts(a,q,b-q,b-q) for q in range(1,b+1))

for b in range(1,6):
    a=[x for x in product(*(range((1<<i)+1) for i in reversed(range(b))))
        if x[0]>0 and all(a>=c for a,c in zip(x,x[1:]))]
    print(b,len(a),min((F(best(x),sum(x)),x) for x in a))
    counts.cache_clear()
for b in range(3,17):
    x=(3<<(b-3),)+tuple(1<<i for i in reversed(range(b-1)))
    print(b,best(x),sum(x),float(F(best(x),sum(x))))
    counts.cache_clear()
