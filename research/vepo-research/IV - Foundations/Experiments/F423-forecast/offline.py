from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import comb,log2
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
types=Counter((w.count(0),w.count(1),max(w.count(i) for i in range(3))) for w in product(range(3),repeat=3))
dp={(0,0,0):1}
for m in range(1,14):
    charge(len(dp)*len(types))
    nxt=Counter()
    for (a,b,t),n in dp.items():
        for (x,y,z),k in types.items():
            nxt[a+x,b+y,t+z]+=n*k
    dp=nxt
    assert sum(dp.values())==27**m
    means=Counter()
    for (a,b,t),n in dp.items():means[a,b]+=t*n
    def total(a,b):return comb(3*m,a)*comb(3*m-a,b)
    assert min(F(v,total(a,b)) for (a,b),v in means.items())==F(means[m,m],total(m,m))
    if m in (3,5,7,9,11,13):
        for w in (F(1),F(4,3),F(5,3)):
            charge(len(dp))
            count=Counter()
            for (a,b,t),n in dp.items():
                if t<=w*m:count[a,b]+=n
            prob=max(F(v,total(a,b)) for (a,b),v in count.items())
            if w==1:assert prob==F(6**m,total(m,m))
            print(m,w,'best',prob,'balanced',prob==F(count[m,m],total(m,m)),'bits per triple',round(-log2(prob)/m,4))
print('with replay',2*units)
