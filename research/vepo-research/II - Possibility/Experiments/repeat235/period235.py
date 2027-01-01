from switch226 import *
from closure import _cut
N=10**12

def dot(pi,x):
    return sum(pi[b.bit_length()-1]for b in bits(x))

def evaluate(s,A,k,p):
    return sum(dot(r,x)for r,x in zip(A,p,strict=True))-k*sum(changes(s,x,y) for x,y in zip(p,p[1:]))

def cycle(g,s,A,k,f):
    d=len(s)
    n=len(A)
    gains=sum(A,[])
    rules=[(-t*d-b.bit_length(),t*d+j.bit_length())for t in range(n)
           for b,m in g.pred.items()for j in bits(m)]
    for t in range(n):
        for i,size in enumerate(s):
            a=t*d+i
            b=((t+1)%n)*d+i
            gains[a]-=k*size
            gains[b]-=k*size
            gains.append(2*k*size)
            rules.extend([(-len(gains),a+1),(-len(gains),b+1)])
    v,z,adj,pending=_cut(gains,rules,0,0,f)
    assert not pending
    p=unpack(g,n,z)
    pi=[]
    for i,size in enumerate(s):
        arcs=adj[len(gains)-d+i]
        assert len(arcs)==3 and arcs[1][0]==(n-1)*d+i and arcs[2][0]==i
        x,y=[adj[b][j][1]for b,cap,j in arcs[1:]]
        w=k*size
        assert 0<=x<=x+y<=2*w
        pi.append(max(y-w,min(0,w-x)))
    assert v==evaluate(s,A,k,p)-k*changes(s,p[-1],p[0])
    u,q=adjust(g,s,A,k,f,pi,[-x for x in pi])
    assert u==v
    return v,p,pi

def unpack(g,n,z):
    return [(z>>(t*len(g.ids)))&g.universe for t in range(n)]

def adjust(g,s,A,k,f,start=(),end=()):
    R=[r[:]for r in A]
    for i,x in enumerate(start):R[0][i]+=x
    for i,x in enumerate(end):R[-1][i]+=x
    v,p=cut(g,s,R,k,f)
    assert v==evaluate(s,R,k,p)
    return v,p

def anchor(s,k,x):
    return [k*size*(1 if x>>i&1 else -1)for i,size in enumerate(s)]
