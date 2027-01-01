from search430 import *
from random import Random
from itertools import accumulate
def axis(seq,ss):
    parts={n:[(0,0)] for n in ss}
    for i,name in enumerate(seq,1):
        v=parts[len(name)]
        s=ss[len(name)]
        x=1<<s.all.index(s.t.bits[name])
        assert not v[-1][1]&x
        v.append((i,v[-1][1]|x))
    return parts

def grid(ss,p,q,L):
    P,Q=axis(p,ss),axis(q,ss)
    m,n=len(p)+1,len(q)+1
    L.charge("cells",m*n)
    changes=[[] for _ in range(m)]
    for k,s in ss.items():
        assert P[k][-1][1]^Q[k][-1][1]==s.m
        L.charge("local",len(P[k])*len(Q[k]))
        last=[(0,0)]*len(Q[k])
        for i,x in P[k]:
            u=v=0
            for t,(j,y) in enumerate(Q[k]):
                a,b=s.cost(x|y)
                c,d=last[t]
                da,db=a-c-u,b-d-v
                if da or db:
                    changes[i].append((j,da,db))
                    L.charge("events",1)
                u,v=a-c,b-d
                last[t]=a,b
    A=[0]*n
    B=[0]*n
    for row in changes:
        for j,u,v in row:
            A[j]+=u
            B[j]+=v
        yield zip(accumulate(A),accumulate(B))

def optimize(ss,p,q,a,b,L,cap):
    n=len(q)+1
    path=[]
    prev=[None]*n
    size=len(a).bit_length()
    for i,line in enumerate(grid(ss,p,q,L)):
        direction=bytearray(n)
        for j,(u,v) in enumerate(line):
            h=max(u-a[i+j],v-b[i+j])
            assert min(u-a[i+j],v-b[i+j])>=0
            best=prev[j] if i+j else 0
            if j and prev[j-1] is not None and (best is None or prev[j-1]<best):
                best=prev[j-1]
                direction[j]=1
            prev[j]=None if h>cap or best is None else best+(1<<(size*h))
        path.append(direction)
    score=prev[-1]
    assert score is not None
    i,j=len(p),len(q)
    out=[]
    while i+j:
        if path[i][j]:
            j-=1
            out.append(q[j])
        else:
            i-=1
            out.append(p[i])
    return score,(score.bit_length()-1)//size,out[::-1]
