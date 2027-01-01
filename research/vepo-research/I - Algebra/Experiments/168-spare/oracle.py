from itertools import product
from collections import Counter
from spare import *
from tiers import model
from math import gcd
def rank(rows):
    piv={}
    for row in rows:
        while any(row):
            a=next(i for i,x in enumerate(row) if x)
            if a not in piv:
                piv[a]=row
                break
            z=piv[a]
            row=[v*z[a]-w*row[a] for v,w in zip(row,z)]
            g=gcd(*row)
            if g>1:row=[v//g for v in row]
    return len(piv)
def rows(r,n,q):
    cap=min(q,r-1)
    for h in tests(r,q):
        assert set(h)==set(range(cap+1))
        yield [2-int(h[i]>h[j])+int(h[i]==0 and h[j]==cap) for i in range(n) for j in range(n)]
def dim(n,q):
    return n if q==1 else n+n*(n-1)//2 if q==2 else 1+n*(n-1)
for n in range(2,9):
    vals=[]
    for q in range(1,9):
        d=rank(rows(n,n,q))
        assert d==dim(n,min(n-1,q))-int(n>=3 and n<=q+1),(n,q,d)
        assert rank(rows(n+1,n,q))==dim(n,q)
        vals.append(d)
    print('rank',n,vals,flush=True)
c=Counter()
for n in [2,3]:
    for q in range(1,5):
        cap=min(n-1,q)
        H=[h for h in product(range(cap+1),repeat=n) if len(set(h))==cap+1]
        by_val={};by_sig={};by_spare={};by_open={}
        for bits in product(range(2),repeat=n*n):
            x={divmod(i,n):1 for i,b in enumerate(bits) if b}
            costs=tuple(cost(x,h,cap) for h in H)
            sig=closed(n,q,x)
            assert by_val.setdefault(costs,sig)==sig and by_sig.setdefault(sig,costs)==costs
            s=closed(n+1,q,x);u=summarize(n,q,x)
            assert by_spare.setdefault(s,u)==u and by_open.setdefault(u,s)==s
            c['bundles']+=1
        print(n,q,len(by_sig),len(by_open))
for n in range(2,6):
    for q in range(1,6):
        for j,h in enumerate(tests(n,q)):
            if j>=12:break
            x=Counter({(0,1):1,(n-1,0):2})
            e=expose(h,3)
            val,got=model(range(n),x+Counter(e),min(n,q+1))
            assert got==h and val==sum(e.values())+cost(x,h,min(q,n-1))
            c['forced']+=1
print(c)
