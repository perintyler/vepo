from seam236 import *
from closure import _cut
from fractions import Fraction

def quotient(g,s,A,k,n,f):
    assert n>=3
    d=len(s)
    t=len(A)
    gains=[m*x for m in (1,n-2,1) for row in A for x in row]
    rules=[(-j*d-b.bit_length(),j*d+q.bit_length())for j in range(3*t)
           for b,a in g.pred.items()for q in bits(a)]
    def edge(a,b,m):
        off=len(gains)
        for i,size in enumerate(s):
            w=m*k*size
            gains[a*d+i]-=w
            gains[b*d+i]-=w
            gains.append(2*w)
            rules.extend([(-len(gains),a*d+i+1),(-len(gains),b*d+i+1)])
        return off
    for j,m in enumerate([1,n-2,1]):
        for z in range(t-1):edge(j*t+z,j*t+z+1,m)
    if n>3:edge(2*t-1,t,n-3)
    a=edge(t-1,t,1)
    b=edge(2*t-1,t*2,1)
    v,x,adj,pending=_cut(gains,rules,0,0,f)
    assert not pending
    path=unpack(g,3*t,x)
    X,Y,Z=path[:t],path[t:2*t],path[2*t:]
    assert v==score(s,A,k,n,X,Y,Z)
    def dual(off):
        pi=[]
        for i,size in enumerate(s):
            arcs=adj[off+i]
            x,y=[adj[b][j][1]for b,cap,j in arcs[1:]]
            w=k*size
            assert 0<=x<=x+y<=2*w
            pi.append(max(y-w,min(0,w-x)))
        return pi
    return v,(X,Y,Z),dual(a),dual(b)

def score(s,A,k,n,x,y,z):
    return (evaluate(s,A,k,x)+(n-2)*evaluate(s,A,k,y)+evaluate(s,A,k,z)
            -k*(changes(s,x[-1],y[0])+(n-3)*changes(s,y[-1],y[0])+changes(s,y[-1],z[0])))

def bound(g,s,A,k,n,f,a,b):
    assert len(a)==len(b)==len(s)
    assert all(max(abs(x),abs(y))<=k*w for x,y,w in zip(a,b,s))
    m=n-2
    p,_=adjust(g,s,A,k,f,end=[-x for x in a])
    q,_=adjust(g,s,A,k,f,start=b)
    R=[[m*x for x in r]for r in A]
    v=[]
    for j in (0,m-1):
        u=[(m-j)*x+j*y for x,y in zip(a,b)]
        z=[-(m-j-1)*x-(j+1)*y for x,y in zip(a,b)]
        v.append(adjust(g,s,R,k*m,f,u,z)[0])
    return Fraction(sum(v),2)+p+q
