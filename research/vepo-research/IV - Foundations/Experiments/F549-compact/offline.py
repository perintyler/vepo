from itertools import product
def build(L,b):
    # Allocate fixed positions for the conditional fragments first.
    W=sum((2*n if n<b else n%b) for n in L)
    offset=W
    always=[]
    optional=[]
    cores=[]
    states=[]
    for h,n in enumerate(L):
        A=[(h,0,i) for i in range(n)]
        B=[(h,1,i) for i in range(n)]
        q,r=divmod(n,b)
        if not q:
            always+=A+B
            states.append(None)
            continue
        s=min(r,b-offset%b)
        t=r-s
        offset+=r
        always+=A[n-s:]+B[:t]
        optional+=B[n-s:]+A[:t]
        for a in (A,B):
            cores.extend(tuple(a[j:j+b]) for j in range(t,n-s,b))
        states.append((t,n-s))
    assert len(always)==W
    edge=always+optional
    pages=[tuple(edge[j:j+b]) for j in range(0,len(edge),b)]+cores
    key={v:i for i,p in enumerate(pages) for v in p}
    assert len(pages)==(2*sum(L)+b-1)//b
    assert len(key)==sum(map(len,pages))==2*sum(L)
    return key,states,(W+b-1)//b
def audit(L,b):
    key,states,start=build(L,b)
    budget=(sum(L)+sum(min(n,b) for n in L)+b-1)//b
    total=start
    for h,n in enumerate(L):
        def query(x,y):
            # x=max A, default -1. y=min B, default n.
            seen=set(range(start))
            def buy(a,i):
                seen.add(key[h,a,i])
            if states[h] is None:
                return x>=y,len(seen)-start
            lo,hi=states[h]
            if x>=hi:
                for i in range(x+1):buy(1,i)
                hit=y<=x
            elif y<lo:
                for i in range(y,n):buy(0,i)
                hit=x>=y
            else:
                for i in range(hi-1,max(x,lo-1),-1):buy(0,i)
                if x>=lo:
                    buy(0,x)
                    for i in range(lo,x+1):buy(1,i)
                hit=x>=lo and y<=x
            return hit,len(seen)-start
        worst=0
        for x in range(-1,n):
            for y in range(n+1):
                hit,c=query(x,y)
                assert hit==(x>=y)
                worst=max(worst,c)
        total+=worst
    assert total<=budget
    return start,total,budget,states
cases=[((5,5,5),3),((3,11,7,1),4)]+[(L,b) for b in range(2,6)
         for L in product(range(1,7),repeat=3)]
units=sum(sum((n+1)**2*(n+2) for n in L) for L,b in cases)
assert units<=750000
for i,(L,b) in enumerate(cases):
    out=audit(L,b)
    if i<2:print(L,b,out)
print("cases",len(cases),"units",units)
