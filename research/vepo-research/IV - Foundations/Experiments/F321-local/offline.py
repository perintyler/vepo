from fractions import Fraction as Q
from math import isqrt
used=0
def reserve(k):
    global used
    assert used+k<=1600000
    used+=k

def funcs(m,y=()):
    x=len(y)
    if x==1<<m:
        yield y
        return
    if not any(y[x^(1<<j)] for j in range(m) if x>>j&1):
        yield from funcs(m,y+(0,))
    yield from funcs(m,y+(1,))
def solve(A):
    n=len(A)
    for j in range(n):
        a=A[j][j]
        assert a
        A[j]=[u/a for u in A[j]]
        for i in range(n):
            if i!=j and A[i][j]:
                A[i]=[u-A[i][j]*v for u,v in zip(A[i],A[j])]
    return [r[-1] for r in A]

for m in range(1,5):
    s=isqrt(m-1)+1
    B=5*s
    N=1<<m
    def psi(t):
        return min(Q(1),max(Q(0),Q(2*t-m,s)))
    adj=[[x^(1<<j) for j in range(m)] for x in range(N)]
    sign=[1-2*(x.bit_count()%2) for x in range(N)]
    def H(x,y):
        a,b=x.bit_count(),y.bit_count()
        return (b-a)*(g[x]+g[y]-psi(a)-psi(b))/2
    def F(x,y):return Q(sign[x]*(g[x]+g[y]),2)
    count=0
    for g in funcs(m):
        count+=1
        reserve(N*(4*m+N))
        M=[]
        for x in range(N):
            t=x.bit_count()
            L=psi(t)
            q=B+(m-2*t)*(g[x]-L)-(t*(L-psi(t-1))+(m-t)*(psi(t+1)-L))/2
            c=sum(g[x]!=g[y] for y in adj[x])
            incoming=sum(max(-H(x,y),0) for y in adj[x])
            assert q>=3*s and q<=B+m
            assert q+Q(c,2)+incoming==B+sum(max(H(x,y),0) for y in adj[x])
            d=sign[x]*(g[x]+Q(c*(2*g[x]-1),2))
            assert d==(m+1)*sign[x]*g[x]-sum(F(x,y) for y in adj[x])
            row=[Q(0)]*N+[d]
            row[x]=q+Q(c,2)+incoming
            for y in adj[x]:row[y]=min(Q(0),H(x,y))
            M.append(row)
        u=solve(M)
        assert max(map(abs,u))<=1
        def mean(x,y):
            return sign[x]*(F(x,y)+H(x,y)*u[x if H(x,y)>0 else y])
        for x in range(N):
            assert all(mean(x,y)==mean(y,x) for y in adj[x])
            assert sum(mean(x,y) for y in adj[x])+sign[x]*B*u[x]==(m+1)*g[x]
    print(m,count)
print("units",used)

