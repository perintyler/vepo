from math import comb,log2,sqrt
from functools import cache
from collections import Counter
from fractions import Fraction
import sys
print(sys.version)
ct=Counter()
def C(n,k):
    return comb(n,k) if 0<=k<=n else 0
@cache
def best(p,h,b,k):
    ct['dp']+=1
    if b<0 or k<0 or not 0<=h<=p:return 0
    if not p:return 1
    ct['arcs']+=4
    bulk=best(p-1,h-1,b,k)+best(p-1,h,b-1,k)
    scout=best(p-1,h-1,b,k-1)+best(p-1,h,b,k)
    return max(scout,bulk)
def center(p,h,b,k):
    return 0 if h<=k else p if p-h<=b else h+b-k
def vol(p,h,b,k,t=None):
    if t is None:t=center(p,h,b,k)
    return sum(C(t,h-i)*C(p-t,i) for i in range(min(k,h)+1) if t-h+i<=b)
for p in range(21):
    for h in range(p+1):
        for b in range(p+1):
            for k in range(p+1):
                z=vol(p,h,b,k)
                assert z==best(p,h,b,k),(p,h,b,k,z,best(p,h,b,k))
                if p<=10:assert z==max(vol(p,h,b,k,t) for t in range(p+1))
                ct['type']+=1
assert ct['dp']<=500000 and ct['arcs']<=3000000
print(ct,flush=True)
def entropy(*args):
    return -sum(x*log2(x) for x in args if x>0)
def rate(b,k):
    if sqrt(b)+sqrt(k)>=1:return 0
    z=(1-b-k)/2
    return 2*entropy(z+k,z+b)-entropy(z,z,b,k)
for B,K in [(0,0),(0,2),(1,1),(4,1),(5,5),(6,5),(8,0)]:
    print('units /20',B,K,'rate',rate(B/20,K/20))
    for p in (20,80,320):
        b,k=p*B//20,p*K//20
        lower,h=max((Fraction(C(p,h),vol(p,h,b,k)),h) for h in range(p+1))
        print(p,h,round((log2(lower.numerator)-log2(lower.denominator))/p,6))

