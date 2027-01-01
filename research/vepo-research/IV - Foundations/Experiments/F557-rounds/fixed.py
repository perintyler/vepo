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
    key,states,first=build(L,b)
    def rate(n):
        k,t=divmod(n,3*b)
        return 4*k*b+min(2*t,t+b)
    two=(sum(map(rate,L))+b-1)//b
    upper=first+sum(n//b+(n//b+2)//3 for n in L)
    assert upper<=two
    local=first
    for h,n in enumerate(L):
        lo,hi=states[h] or (0,0)
        q=n//b
        a=min(q//2,(q+2)//3)
        def work(x,y):
            seen=set(range(first))
            A=[key[h,0,i] for i in range(n)]
            B=[key[h,1,i] for i in range(n)]
            # Singleton mark positions are observed only on purchased pages.
            def buy(l,r):
                seen.update(l)
                seen.update(r)
            if q:
                if x>=hi:buy([],B[:x+1])
                elif y<lo:buy(A[y:],[])
                else:
                    beg,end=lo+b*a,hi-b*a
                    buy(A[end:hi],B[lo:beg])
                    if x>=end:buy([],B[beg:hi])
                    elif y<beg:buy(A[lo:end],[])
                    else:buy(A[beg:end],B[beg:end])
            if x>=y:
                assert A[x] in seen and B[y] in seen
            else:
                assert max([x]+[i for i,p in enumerate(A) if p not in seen])<min(
                        [y]+[i for i,p in enumerate(B) if p not in seen])
            return len(seen)-first
        local+=max(work(x,y) for x in range(-1,n) for y in range(n+1))
    assert local<=upper
    return local,upper,two
fixtures=[((3*b-1,)*b,b) for b in range(3,11)]
fixtures.extend([((3,9,7,1),4),((1,4,17,29,39),3),((32,43,44),2)])
units=8*sum(sum((n+1)**2 for n in L) for L,b in fixtures)
assert 3*units<=1500000
for L,b in fixtures:print(b,L[0],audit(L,b))
print("units",units)
