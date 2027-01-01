from itertools import product,combinations
from math import comb
def count(q,s):
    total=0
    for u in range(s+1):
        for v in range(s-u+1):
            p,t=q-u,q-v
            m=q-s+u+v
            for a in range(v+1):
                for b in range(u+1):
                    if a+b+u+v>s:continue
                    total+=comb(p,a)*comb(t,b)*sum(comb(m-1,k) for k in range(v-a+1))*sum(comb(m-1,k) for k in range(u-b+1))
    return total

def sets(n,q):
    return [sum(1<<i for i in bits) for j in range(q+1) for bits in combinations(range(n),j)]
def check(q,s):
    n=3*q-s
    I=range(q,n-q)
    middle=sum(1<<i for i in I)
    legal=0
    for a,b in product(sets(n,q),repeat=2):
        p=((b+1)&-(b+1)).bit_length()-1
        u=((1<<n)-1-a).bit_length()
        if u-p+(a&((1<<p)-1)).bit_count()+(b>>u).bit_count()>q:continue
        legal+=1
        k=(a&middle).bit_count()
        assert b&1 and k<=s and a.bit_count()+b.bit_count()>=2*q-s
        if s and k==s:assert a.bit_count()==b.bit_count()==q
    assert legal==count(q,s)
    print(n,q,s,legal)

cases=((3,0),(3,1),(3,2),(4,2))
units=sum(sum(comb(3*q-s,i) for i in range(q+1))**2 for q,s in cases)+50000
assert units<=750000,units
for q,s in cases:check(q,s)
for q in (10,50,100):
    print("large",q,[count(q,s) for s in range(3)])
    for s in (1,2):
        n=3*q-s
        assert (n-q)>=s*2**s
        for k in range(s+1):
            floor=2*q-s*(k<s)+(n-q)*2**(-k)
            assert floor>=2*q+(n-q)*2**(-s)
print("units",units)
