from itertools import product
from math import comb
def local(n,b,a,c,u):
    k,r=divmod(n,3*b)
    d=max(0,r-b)
    three=a+c<=(2*k+1)*b+d
    for mask in range(1,16):
        i,j,x,y=active=[mask>>h&1 for h in range(4)]
        sizes=(a,c,u,u)
        if not (i+x and j+y): continue
        if three and x and y: continue
        if any(t and not v for t,v in zip(active,sizes)):continue
        slots=(2+x+y)*k if three else 4*k
        assert sum(t*v for t,v in zip(active,sizes))<=(1+slots)*b+d
def make(n,b):
    k,r=divmod(n,3*b)
    pool=[]
    pages=[]
    for side in (0,1):
        def key(i):return n-1-i if side==0 else n+i
        x=k*b+(0 if r<=b else (r%b if not side else b))
        y=k*b+(0 if r<=b else (b if not side else r%b))
        # x outer probe on this side. y is opposite probe size.
        for j in range(0,x//b*b,b): pages.append((0,{key(i) for i in range(j,j+b)}))
        pool.extend(key(i) for i in range(x//b*b,x))
        lo=x
        if r<=b:
            pool.extend(key(i) for i in range(lo,lo+r))
            lo+=r
        for j in range(lo,n-y,b):
            pages.append((1+side,{key(i) for i in range(j,j+b)}))
        for j in range(n-y,n,b):
            pages.append((3+side,{key(i) for i in range(j,min(j+b,n))}))
    budget=4*k*b+min(2*r,r+b)
    assert sorted(pool+[x for _,p in pages for x in p])==list(range(2*n))
    assert all(1<=len(p)<=b for _,p in pages)
    # The pooled central reads are extra first observations. Policy ignores
    # them until the second wave to implement the original branching rule.
    x=k*b+(0 if r<=b else r%b)
    y=k*b+(0 if r<=b else b)
    for i in range(-1,n):
        for j in range(n+1):
            left=i>=n-x
            right=j<y
            extra=() if left and right else (2,4) if left else (1,3) if right else (1,2)
            read=[p for t,p in pages if t==0 or t in extra]
            assert len(read)*b+len(pool)<=budget
            seen=set(pool).union(*read)
            if i>=j: assert i in seen and n+j in seen
            else:
                top=max([i]+[v for v in range(n) if v not in seen])
                bot=min([j]+[v for v in range(n) if v+n not in seen])
                assert top<bot
    return (budget,len(pool),sum(b-len(p) for t,p in pages))
cases=list(product(range(1,16),range(1,5)))
units=sum(15*comb(n+3,3)+12*(n+1)**2 for n,b in cases)
assert units<=750000
for n,b in cases:
    for a in range(n+1):
        for c in range(n-a+1):
            for u in range(n-a-c+1):local(n,b,a,c,u)
    plan=make(n,b)
    if b==3:print(n,b,plan)
print('units',units)
