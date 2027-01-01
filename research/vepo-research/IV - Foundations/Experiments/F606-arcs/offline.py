from itertools import combinations
from math import comb
def parts(n):
    if not n:
        yield ()
        return
    for p in parts(n-1):
        for a in range(max(p,default=-1)+2):yield p+(a,)
def valid(w):
    return not any(w[i]==w[k]!=w[j]==w[l] for i,j,k,l in combinations(range(len(w)),4))
def pairs(n):
    return list(combinations(range(n),2))
def vectors(n):
    return [sum(1<<t for t,(i,j) in enumerate(pairs(n)) if (a<=i<z)!=(a<=j<z)) for a,z in pairs(n)]
def test(n):
    vs=vectors(n)
    q=pairs(n)
    count=0
    for w in parts(n):
        if not valid(w):continue
        count+=1
        mask=sum(1<<t for t,(i,j) in enumerate(q) if w[i]==w[j])
        avail=0
        for v in vs:
            if not v&mask:avail|=v
        assert avail^mask==(1<<len(q))-1
        a=[v for v in w if w.count(v)>1]
        K=sum(x==a[i-1] for i,x in enumerate(a))
        want=(K+1)//2
        free=mask
        passed=False
        for k in range(want+1):
            def ok(s):
                m=free
                for v in s:m&=~v
                return not m
            if any(ok(s) for s in combinations(vs,k)):
                passed=True
                break
        assert k==want and passed
    print(n,count)
# Bell and Catalan bounds. Precharge all triples of cuts for n<=6
# once per noncrossing word, stopping at the first successful size.
limits=[(2,2),(5,5),(15,14),(52,42),(203,132)]
units=10000
for n,(bell,cat) in enumerate(limits,2):
    l=comb(n,2)
    units+=bell*comb(n,4)+cat*(l*3+n*n+sum((i+1)*comb(l,i) for i in range((n+1)//2+1)))+l*l
assert units<=750000,units
for n in range(2,7):test(n)
print("units",units)
