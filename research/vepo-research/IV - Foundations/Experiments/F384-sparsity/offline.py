from itertools import combinations,product
from collections import Counter
from fractions import Fraction as F
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
def solve(data,d,k):
    out={}
    def query(A):
        charge(1)
        m=Counter()
        for x,v in data.items():m[tuple(x[i] for i in A)]+=v
        for x,v in out.items():m[tuple(x[i] for i in A)]-=v
        return {x:v for x,v in m.items() if v}
    def isolate(pattern):
        indices=tuple(pattern)
        values=tuple(pattern.values())
        atom=[None]*d
        split=None
        for i in range(d):
            if i in pattern:
                atom[i]=pattern[i]
                continue
            assert len(indices)+1<=k
            row={x[-1]:v for x,v in query(indices+(i,)).items() if x[:-1]==values}
            if len(row)>1:
                split=(i,row)
                break
            atom[i],=row
        if split is None:return tuple(atom),next(iter(row.values()))
        if len(indices)==k-1:return None
        i,row=split
        for val in row:
            r=isolate({**pattern,i:val})
            if r:return r
    while query(()):
        r=isolate({})
        if r is None:return None
        x,v=r
        assert x not in out and v>0
        out[x]=v
    return out
for d,k in [(3,2),(4,2),(4,3)]:
    V=list(product(range(2),repeat=d))
    cases=0
    for n in range(1,2**k):
        for A in combinations(V,n):
            if d==4 and k==3 and cases>=1200:break
            H={x:F((i+1)**2,2*i+3) for i,x in enumerate(A)}
            assert solve(H,d,k)==H
            cases+=1
    B=[{x:1 for x in V if sum(x[:k+1])%2==i and not any(x[k+1:])} for i in (0,1)]
    for J in combinations(range(d),k):
        charge(1)
        assert len({tuple(sorted(tuple(x[j] for j in J) for x in b)) for b in B})==1
    assert solve(B[0],d,k)==None
    print(d,k,cases)
print('projection queries and controls with replay',units*2)
