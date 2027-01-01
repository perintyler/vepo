from fractions import Fraction as F
from math import comb as C, factorial, log2, prod
from itertools import combinations
used=0
def reserve(n):
    global used
    assert used+n<=170000
    used+=n

def law(m,b,x):
    g=(2*m-1)//3
    r=m-b
    if not b:
        base=[(1,0,F(3,4)),(0,1,F(1,4))] if m%2 else [(0,0,1)]
    else:
        base=[(1,0,1)] if r%2 else [(0,0,F(1,2)),(2,0,F(1,2))]
    t=int(x*g)
    for s,f,w in base:
        singles,full=s+3*t,f+t
        doubles=(r-singles-3*full)//2
        counts=(g-singles-doubles-full,singles,doubles,full)
        assert min(counts)>=0 and sum(i*v for i,v in enumerate(counts))==r
        yield counts,F(w)

def info(g,r,law):
    H=0
    for counts,w in law:
        size=factorial(g)//prod(factorial(a) for a in counts)*3**sum(counts[1:3])
        H+=float(w)*(log2(size)-log2(w))
    return (log2(C(3*g,r))-H)/g

def profile(m,b,x):
    reserve(18)
    N=2*m-1
    g=N//3
    r=m-b
    p=F(m,N)
    rows=list(law(m,b,x))
    c=sum(q[3]*w for q,w in rows)
    pair=F(r*(r-1),N*(N-1))
    assert sum((q[2]+3*q[3])*w for q,w in rows)==N*pair
    assert sum((g-q[0])*w for q,w in rows)==F(m,2)+c
    u=c/g
    v=(pair*(r-2)-u)/(N-3)
    z=(pair*(r-2)-4*v)/(N-6)
    assert max(3*F(r,N)-6*pair+3*y for y in [u,v,z])<=p,(m,b,x,u,v,z)
    if not x:assert c==F((1-b)*(m%2),4)
    return info(g,r,rows)
for m in range(5,301,3):
    for b in (0,1):
        profile(m,b,0)
        if m>=50:
            for x in (F(1,32),F(1,16),F(3,32),F(1,8)):
                v=profile(m,b,x)
                if m in (50,299) and b==0:print(2*m,x,round(v,5))
for b in (0,1):
    states={}
    for bits in combinations(range(9),5-b):
        S=set(bits)
        counts=tuple(sum(len(S&set(range(j,j+3)))==i for j in (0,3,6)) for i in range(4))
        states.setdefault(counts,[]).append(S|({9} if b else set()))
    masks=[]
    for q,w in law(5,b,0):
        masks.extend((S,w/len(states[q])) for S in states[q])
    for k in (2,3,4):
        reserve(C(10,k)*len(masks))
        vals=[sum(w for S,w in masks if len(S.intersection(T))==1)
              for T in combinations(range(10),k)]
        assert max(vals)<=F(5,9)
        print('anchor',b,'size',k,'worst',max(vals))
print('charged',used)
