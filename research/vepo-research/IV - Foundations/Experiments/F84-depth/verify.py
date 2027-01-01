from random import Random
from itertools import product
from math import log2,ceil
charged=0
def charge(n=1):
    global charged
    assert charged+n<=125000
    charged+=n

rng=Random(84)
def tree(k,r,cost):
    charge()
    if r==1:
        return k,0,k*cost,[(cost,k)]
    a=rng.randint(0,min(2,k))
    w=[rng.randint(1,9) for i in range(1<<a)]
    p=[v/sum(w) for v in w]
    h=-sum(v*log2(v) for v in p)
    A=h
    num=0
    total=h*(cost+a)
    terms=[(cost+a,h)]
    for v in p:
        B,e,W,parts=tree(k-a,r-1,cost+a)
        A+=v*B
        num+=v*(k-a)*B*e
        total+=v*W
        terms.extend((c,t*v) for c,t in parts)
    e=(a*A+num)/(k*A) if k*A else 0
    return A,e,total,terms
for depth in range(2,7):
    for _ in range(36):
        k=rng.randint(6,20)
        A,e,W,terms=tree(k,depth,0)
        assert abs(k*A*e-W)<1e-9
        for u in [0.125,0.25,0.5]:
            survived=sum(v for c,v in terms if c<=u*k)
            assert survived>=A*(1-e/u)-1e-9
print("trees",charged,flush=True)

for j in (12,13,14):
    k=1<<j
    b=ceil(k/j)
    for m in (k,k*j):
        # Occupancy for complete cyclic distances plus one partial distance.
        charge(b)
        t,s=divmod(m,b)
        assert t+1<b/2
        deg=[2*t+int(i<s)+int((i-t-1)%b<s) for i in range(b)]
        assert sum(deg)==2*m and max(deg)<=2*ceil(m/b)
        print(j,m,max(deg),charged,flush=True)

# Toy four-wave source. Three waves for the competing strategy. Mix gate
# guesses with arbitrary on-path and delayed selectors. All payloads share
# a fixed response bit here to exercise divergence on both possible values.
m,n,b=8,4,5
code=[(i,(i+d)%b) for d in (1,2) for i in range(b)]
def run(labels,bit,seed,shadow):
    hit=0
    prior=seed
    path=[]
    for t in range(3):
        count=1+prior%3
        for j in range(count):
            level=(prior+2*j+t)%4
            gate=tuple((prior//(3**h)+j)%(m if h<2 else n) for h in range(level))
            enabled=labels[:level]==gate
            if level==3:
                hit+=int(enabled)
                x=enabled and bit
            elif level==0:
                x=(labels[0]>>(j%3))&1
            else:
                x=enabled and ((j+prior)%b in code[labels[level]])
            if shadow and level>t and t<2:x=0
            path.append(int(x))
        prior=prior*7+sum((j+1)*v for j,v in enumerate(path))
    return hit,path
C=0
for seed in range(12):
    charge(2*2*m*m*n)
    real=fake=diff=0
    for a,h,t,bit in product(range(m),range(m),range(n),range(2)):
        u,P=run((a,h,t),bit,seed,False)
        v,Q=run((a,h,t),bit,seed,True)
        assert u<=v+9*int(P!=Q)
        real+=u
        fake+=v
        diff+=P!=Q
    N=2*m*m*n
    assert fake<=N*(9/n+9/(m*n)) and real<=fake+9*diff
    C+=diff
assert C>0
print("shadow",C,charged)

