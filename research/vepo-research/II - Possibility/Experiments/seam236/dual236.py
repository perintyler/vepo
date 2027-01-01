from pin235 import *
from closure import _cut

def middle(g,s,A,k,f):
    d=len(s)
    n=len(A)
    gains=sum(A,[])
    rules=[(-t*d-b.bit_length(),t*d+j.bit_length())for t in range(n)
           for b,m in g.pred.items()for j in bits(m)]
    for t in range(n-1):
        for i,size in enumerate(s):
            a=t*d+i
            b=(t+1)*d+i
            gains[a]-=k*size
            gains[b]-=k*size
            gains.append(2*k*size)
            rules.extend([(-len(gains),a+1),(-len(gains),b+1)])
    assert len(rules)<80000
    v,z,adj,pending=_cut(gains,rules,0,0,f)
    assert not pending
    p=unpack(g,n,z)
    pi=[]
    for i,size in enumerate(s):
        arcs=adj[n*d+(n//2-1)*d+i]
        assert len(arcs)==3
        x,y=[adj[b][j][1]for b,cap,j in arcs[1:]]
        w=k*size
        assert 0<=x<=x+y<=2*w
        pi.append(max(y-w,min(0,w-x)))
    assert v==evaluate(s,A,k,p)
    return v,p,pi

def gap(g,s,A,k,f,v,p,r,pi):
    H=A*r
    npi=[-x for x in pi]
    u,_=adjust(g,s,A,k,f,pi,npi)
    if u!=v:return None
    l,_=adjust(g,s,H,k,f,end=npi)
    u,_=adjust(g,s,H,k,f,start=pi)
    m,x=adjust(g,s,H,k,f,end=anchor(s,k,p[0]))
    z,y=adjust(g,s,H,k,f,start=anchor(s,k,p[-1]))
    lower=m+z-k*(changes(s,p[0],0)+changes(s,p[-1],0)-changes(s,p[-1],p[0]))
    assert evaluate(s,H+A+H,k,x+p+y)==lower+v
    assert l+u>=lower
    return l+u-lower,lower-2*r*v,x,y
