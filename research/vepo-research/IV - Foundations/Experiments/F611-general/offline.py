from itertools import combinations,product
from collections import Counter
def verify(n):
    pairs=list(combinations(range(n),2))
    cuts=[(1<<j)-(1<<i) for i,j in pairs]
    intervals=[(1<<(j+1))-(1<<(i+1)) for i,j in pairs if j<n-1]
    # use gap 0..n-1, 0 and n−1 extreme. Canonical cuts avoid site n−1.
    limits=[min(c.bit_count(),n-c.bit_count()) for c in cuts]
    incidence=[sum(1<<k for k,(a,b) in enumerate(pairs) if v in (a,b)) for v in range(n)]
    crosses=[sum(1<<k for k,(a,b) in enumerate(pairs) if ((c>>a)^(c>>b))&1) for c in cuts]
    def match(G):
        if not G:return 0
        if any(G&~row==0 for row in incidence):return 1
        return 2
    allrows=list(product(*(range(t+1) for t in limits)))
    raw,canonical=[dict.fromkeys(allrows,n*n) for _ in range(2)]
    for g in range(1<<len(pairs)):
        key=tuple(match(g&x) for x in crosses)
        raw[key]=min(raw[key],g.bit_count())
    def contribution(mask,c):
        return min((mask&c).bit_count(),(mask&~c).bit_count())
    for m in range(1<<n):
        q=m.bit_count()
        if q%2==0:
            key=tuple(contribution(m,c) for c in cuts)
            canonical[key]=min(canonical[key],q//2)
        elif n%2:
            other=(1<<n)-1-m
            key=tuple(contribution(m,c)+contribution(other,c) for c in cuts)
            canonical[key]=min(canonical[key],(n+q-2)//2)
    for row in reversed(allrows):
        for i,t in enumerate(row):
            if t:
                x=row[:i]+(t-1,)+row[i+1:]
                raw[x]=min(raw[x],raw[row])
                canonical[x]=min(canonical[x],canonical[row])
    assert raw==canonical
    linear=tuple(t if c in intervals else 0 for c,t in zip(cuts,limits))
    assert raw[linear]==(n//2 if n%2==0 else n-2)
    print(n,len(raw),sorted(Counter(raw.values()).items()),"max linear",raw[linear])
units=sum(2**k*k*(n+1)+rows*k*3+2**n*k*4 for n,k,rows in
          ((2,1,2),(3,3,8),(4,6,144),(5,10,7776)))
assert units<=750000
for n in range(3,6):verify(n)
print("units",units)
