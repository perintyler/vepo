from itertools import permutations,combinations
from math import factorial
units=sum(n*factorial(m) for m,n in ((6,156),(5,34),(4,11),(3,4),(2,2)))+156*(6*64+729+128)
assert units<750000
def graphs(n,limit):
    ed=list(combinations(range(n),2))
    idx={e:j for j,e in enumerate(ed)}
    seen=set()
    cnt=0
    for mask in range(1<<len(ed)):
        if mask in seen: continue
        cnt+=1
        assert cnt<=limit
        edges=[e for j,e in enumerate(ed) if mask>>j&1]
        for p in permutations(range(n)):
            seen.add(sum(1<<idx[tuple(sorted((p[i],p[j])))] for i,j in edges))
        yield edges
    assert cnt==limit
def calc(n,edges,w):
    a=[0]*n
    for i,j in edges:
        a[i]|=1<<j
        a[j]|=1<<i
    N=1<<n
    neigh=[0]*N
    W=[0]*N
    D=[0]*N
    for s in range(1,N):
        i=(s&-s).bit_length()-1
        neigh[s]=neigh[s&(s-1)]|a[i]
        W[s]=W[s&(s-1)]+w[i]
        if s&neigh[s]:
            D[s]=min(w[i]+max(D[s^(1<<i)],W[a[i]&s]+D[s&~(a[i]|1<<i)])
                     for i in range(n) if s>>i&1)
    ans=sum(w)
    for s in range(N):
        t=s
        cost=0
        while True:
            if not t&neigh[t]:
                must=neigh[t]&~s
                rest=(N-1)&~(s|must)
                cost=max(cost,W[must]+W[rest&neigh[rest]])
            if not t: break
            t=(t-1)&s
        ans=min(ans,W[s]+cost)
    return D[-1],ans
for n,count in [(6,156)]:
    gaps=[]
    for edges in graphs(n,count):
        a,b=calc(n,edges,[1]*n)
        assert a<=b<=2*a
        if b>a:
            gaps.append((a,b,edges))
    print(n,len(gaps),gaps[:3])
print("units",units)
