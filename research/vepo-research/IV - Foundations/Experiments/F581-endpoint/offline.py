from itertools import combinations
from fractions import Fraction as F
from math import comb,prod

def T(d,x):
    a,b=F(1),x
    for _ in range(d):a,b=b,2*x*b-a
    return a

def solve(k,t,p):
    def h(j,i):return F(comb(j,i)*comb(k-j,t-i),comb(k,t))
    f=[]
    for j in range(t+1):
        f.append((p[j]-sum(v*h(j,i) for i,v in enumerate(f)))/h(j,j))
    assert all(sum(v*h(j,i) for i,v in enumerate(f))==p[j] for j in range(k+1))
    return max(f)-min(f)
def check(k,t,d):
    def alt(nodes,x):
        return sum((-1)**i*prod(F(x-b,a-b) for b in nodes if b!=a) for i,a in enumerate(nodes))
    # Dual certificates, with primal checked against all grid points.
    m,nodes=min((alt(nodes,0),nodes) for nodes in combinations(range(1,k+1),d+1))
    z=[alt(nodes,j)/(1+m) for j in range(k+1)]
    e=1/(1+m)
    assert max(abs(v-(j==0)) for j,v in enumerate(z))==e
    q=[T(d,F(k+1-2*j,k-1)) for j in range(k+1)]
    p=[v/(1+q[0]) for v in q]
    a=1/(1+q[0])
    assert e<=a<1/q[0]
    r=solve(k,t,p)
    s=solve(k,t,z)
    return e,a,s,r
cases=[(k,t,d) for k in range(3,11) for t in {k-1,min(4,k-1)} for d in range(1,min(4,t)+1)]
cases=sorted(set(cases))
units=sum((comb(k,d+1)+2*k)*(d+1)**2+6*(k+1)**2 for k,t,d in cases)
assert units<=750000,units
rows={c:check(*c) for c in cases}
for c in [(4,3,2),(8,4,4),(10,9,4)]:print(c,rows[c])
print("strict",sum(e<a for e,a,s,r in rows.values()),"larger range",sum(s>r for e,a,s,r in rows.values()),"of",len(rows))
print("units",units)
