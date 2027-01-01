from fractions import Fraction as F
from itertools import product
from collections import Counter
units=0
def charge(n):
    global units
    assert units+n<=750000
    units+=n
h=5
V=list(product(range(h+1),repeat=2))
N=len(V)
D={v:F(i,N) for i,v in enumerate(V)}
scale=2*h+2
G={(i,j):scale*(i*i+j*j+(i-j)**2) for i,j in V}
def menu(k):
    charge(2*h*h*(N+5))
    L={v:G[v]+(D[v]**k if k else 0) for v in V}
    out=[]
    for i,j in product(range(h),repeat=2):
        for first in (0,1):
            a,b=L[i,j],L[i+1,j+1]
            x=L[i+1,j]-a if first==0 else b-L[i,j+1]
            y=b-a-x
            c=a-i*x-j*y
            assert all(c+x*u+y*v<=L[u,v] for u,v in V)
            out.append((c+h*(x+y),c+h*y,c))
    return out
def value(M,u):
    charge(len(M)*len(u)*3)
    return sum(max(sum(x*y for x,y in zip(col,a)) for a in u) for col in M)/3
def project(M):
    r=Counter()
    for col in M:
        w=sum(col)
        if not w:continue
        u,v=h*col[0]/w,h*(col[0]+col[1])/w
        i,j=int(u),int(v)
        x,y=u-i,v-j
        for pt,m in [((i,j),1-max(x,y)),((i+1,j+1),min(x,y)),
                     ((i+int(x>y),j+int(y>x)),abs(x-y))]:
            if m:
                assert pt[0]<=pt[1] and pt in D
                r[pt]+=w*m/3
    return r
A=[(F(7,10),F(2,10),F(4,10)),(F(3,10),F(8,10),F(6,10))]
B=[(F(5,10),F(1,10),F(9,10)),(F(5,10),F(9,10),F(1,10))]
S=[(F(1),)*3,(F(0),)*3]
scores=[menu(k) for k in range(24)]
P=max(abs(F(x)) for u in scores for a in u for x in a)
scores=[[tuple((x+P)/(2*P) for x in a) for a in u] for u in scores]
for M,Q in ((A,B),(A,A),(A,S)):
    nu=project(M)
    nu.subtract(project(Q))
    nu={v:y for v,y in nu.items() if y}
    gaps=[value(M,u)-value(Q,u) for u in scores]
    moments=[2*P*(g-gaps[0]) for g in gaps]
    assert all(y==sum(w*D[v]**k for v,w in nu.items()) for k,y in enumerate(moments))
    # Use the known candidate support here,
    # then recovering its individual masses from the measurements.
    charge(24*(len(nu)+1)**2)
    for v in nu:
        a=[1]
        for u in nu:
            if u!=v:
                a=[(x-D[u]*y)/(D[v]-D[u]) for x,y in zip([0]+a,a+[0])]
        assert sum(x*y for x,y in zip(a,moments))==nu[v]
    print('signed support',len(nu),'moments',len(moments),'denominator bits',
          max(F(x).denominator.bit_length() for x in moments))
print('with replay',2*units)
