from itertools import product
from random import Random
from collections import Counter
rng=Random(810)
counts=Counter()

def check(a,b,c):
    n=len(a)
    arrays=(a,b,[-v for v in c[::-1]])
    shifts=[min(q) for q in arrays]
    C=1+max(max(q)-min(q) for q in arrays)
    M=2*C
    K=M+C*(n-1)+1
    weights={}
    left=[]
    right=[]
    for name,q in enumerate(arrays):
        specials=[(name,'s',i) for i in range(n)]
        relays=[(name,'r',i) for i in range(n-1)]
        for i,t in enumerate(specials):weights[t]=16+K-C*i+q[i]-min(q)
        for t in relays:weights[t]=16+M
        left.extend(specials+relays)
        for j,t in enumerate(reversed(specials)):
            right.append(t)
            if j<n-1:right.append(relays[j])
    def sep(w,z):
        return [(z,0)]+[v for j,x in enumerate(w) for v in (x,(z,j+1))]
    x,y=sep(left,'l'),sep(right,'r')
    a0=[(i,j,weights[u]-16) for i,u in enumerate(x) for j,v in enumerate(y) if u==v]
    assert len(a0)==6*n-3
    dp=[0]*len(a0)
    for _ in range(n+2):
        dp=[w+max([0]+[d for (u,v,_),d in zip(a0,dp) if u<i and v<j]) for i,j,w in a0]
    found=max(dp)-3*K-C*(n-1)+sum(shifts)
    expected=max(a[i]+b[j]-c[i+j] for i in range(n) for j in range(n-i))
    assert found==expected,(found,expected,a,b,c)
    counts.update(cases=1,upper=found<=0,matches=len(a0),letters=len(x)+len(y))

for row in product([-1,0,1],repeat=6):check(row[:2],row[2:4],row[4:])
for _ in range(1000):
    n=rng.randint(1,12)
    check(*[[rng.randint(-50,50) for _ in range(n)] for _ in range(3)])
print(counts)
