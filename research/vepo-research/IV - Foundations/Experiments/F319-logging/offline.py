from math import isqrt
from collections import deque
used=0
def reserve(n):
    global used
    assert used+n<=1400000
    used+=n
def solve(g,m):
    N=1<<m
    src=N+1
    sink=src+1
    adj=[{} for _ in range(sink+1)]
    def edge(x,y,c1,c2):
        adj[x][y]=c1
        adj[y][x]=c2
    s=[1-2*(x.bit_count()%2) for x in range(N)]
    b=[a*v*(m+1) for a,v in zip(s,g)]
    b.append(-sum(b))
    C=6*(1+isqrt(m))
    for x in range(N):
        edge(x,N,C,C)
        for i in range(m):
            if not x>>i&1: edge(x,x^(1<<i),6,6)
    for x,a in enumerate(b):
        if a>0:edge(src,x,a,0)
        if a<0:edge(x,sink,-a,0)
    while sum(adj[src].values()):
        reserve(sum(len(d) for d in adj))
        Q=deque([src])
        parent={src:None}
        while Q and sink not in parent:
            x=Q.popleft()
            for y,c in adj[x].items():
                if y not in parent and c:
                    parent[y]=x
                    Q.append(y)
        y=sink
        path=[]
        while y!=src:
            path.append((parent[y],y))
            y=parent[y]
        c=min(adj[x][y] for x,y in path)
        for x,y in path:
            adj[x][y]-=c
            adj[y][x]+=c
    def estimator(x,y):
        return s[x]*((C if y==N else 6)-adj[x][y])
    for x in range(N):
        yi=[estimator(x,x^(1<<i)) for i in range(m)]
        assert yi==[estimator(x^(1<<i),x) for i in range(m)]
        vals=yi+[estimator(x,N)]
        assert sum(vals)==(m+1)*g[x]
        assert sum(t*t for t in vals)<=180*(m+1)

def monotone(m,y=()):
    x=len(y)
    if x==1<<m:
        yield y
        return
    if not any(y[x^(1<<i)] for i in range(m) if x>>i&1):
        yield from monotone(m,y+(0,))
    yield from monotone(m,y+(1,))
for m in range(1,5):
    count=0
    N=1<<m
    for g in monotone(m):
        if m<=3:
            reserve((1<<N)*N)
            for z in range(1<<N):
                A=[x for x in range(N) if z>>x&1]
                bd=sum(1 for x in A for i in range(m) if not z>>(x^(1<<i))&1)
                bal=sum((-1)**x.bit_count()*g[x] for x in A)
                assert (m+1)*abs(bal)<=6*bd+6*(1+isqrt(m))*len(A)
        solve(g,m)
        count+=1
    print("dimension",m,"tables",count)
print("units",used)

