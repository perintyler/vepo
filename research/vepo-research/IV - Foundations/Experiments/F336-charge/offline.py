from fractions import Fraction as Q
from math import comb
from functools import cache
from itertools import product
used=0
def charge(n=1):
    global used
    assert used+n<=885000
    used+=n
def C(m,r):
    return comb(m,r) if 0<=r<=m else 0
def solution(k,m,r):
    charge(k)
    c=[C(k-1,j)*C(m,r-j) for j in range(k)]
    assert sum(c)==C(m+k-1,r)
    u=list(map(Q,c))
    d=0
    for j,v in enumerate(c):
        gap=v-(k-j)*(c[j-1] if j else 0)-(j+1)*(c[j+1] if j<k-1 else 0)
        if gap>0:
            assert not d and j in (0,k-1)
            d=gap
            u[j]-=Q(d,k+1)
    target=Q(sum(c)*(k-1),k)+Q(d,k*(k+1))
    D=[a-b for a,b in zip([0]+u,u+[0])]
    score=sum(max(0,x) for x in D)
    for j,v in enumerate(c):
        score+=max(0,v-Q(k-j,k)*max(0,-D[j])-Q(j+1,k)*max(0,D[j+1]))
    assert score==target
    return u,target,d

def exact(k,m,r,h):
    @cache
    def dp(t,y,u,x):
        if t==m and u.bit_count()==1:
            return h[x]-h[x|u] if y+x.bit_count()==r else 0
        if not u:return 0
        if y+x.bit_count()>r or y+x.bit_count()+m-t+u.bit_count()<=r:return 0
        vals=[]
        if t<m:
            vals.append(dp(t+1,y,u,x)+dp(t+1,y+1,u,x))
        for b in (1<<i for i in range(k)):
            if b&u:vals.append(dp(t,y,u^b,x)+dp(t,y,u^b,x|b))
        charge(len(vals))
        return min(vals)
    return dp(0,0,(1<<k)-1,0)

def test(k,m,r,hs):
    u,target,d=solution(k,m,r)
    worst=0
    for h in hs:
        # h indicates positive sign. Symmetric tree adds low minus high.
        avg=[Q(sum(v for i,v in enumerate(h) if i.bit_count()==j),C(k,j)) for j in range(k+1)]
        cost=sum(a*(b-c) for a,b,c in zip(u,avg,avg[1:]))
        worst=max(worst,cost-exact(k,m,r,h))
    assert worst==target,(k,m,r,worst,target)
    print(k,m,r,d,target,used)

for k in (2,3):
    for m in range(1,4):
        for r in range((m+k-1)//2+1):
            test(k,m,r,product((0,1),repeat=1<<k))

# Four special checks, sign depends only on count inside either of two pairs.
hs=[tuple(h[(x&3).bit_count()+3*(x>>2).bit_count()] for x in range(16))
    for h in product((0,1),repeat=9)]
hs.extend(tuple((x&1)^int((x>>1).bit_count()==j) for x in range(16)) for j in (-1,0,1,2,3))
for r in range(3):test(4,1,r,hs)
cases=plus=0
for k in range(1,22):
    for m in range(1,22):
        for r in range(k+m):
            _,_,d=solution(k,m,r)
            cases+=1
            plus+=int(d>0)
print("formula",cases,plus)
print("units",used)

