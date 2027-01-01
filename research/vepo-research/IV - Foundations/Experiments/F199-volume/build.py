from math import isqrt,ceil
from collections import Counter
def build(q,h,k):
    m=(q-1)*h
    R=[]
    P=[]
    def add(xs):
        R.append(tuple(xs))
        return len(R)-1
    for start in range(0,m,k):
        full=[add(range(i,min(i+h,start))) for i in range(0,start,h)]
        for end in range(start+1,min(start+k,m)+1):
            P.append(full+[add(range(start,end))])
    for j,start in enumerate(range(0,h,k)):
        fresh=[]
        full=[[] for _ in range(q-1)]
        for c in range(h):
            column=list(range(c,m+start,h))
            if c<start:fresh.append(column.pop(j%q))
            for row,x in zip(full,column,strict=True):row.append(x)
        f=[add(row) for row in full]
        for c in range(start,min(h,start+k)):
            fresh.append(m+c)
            P.append(f+[add(fresh)])
    return R,P
def run():
    steps=0
    for q,h in [(2,6),(2,16),(2,64),(2,144),(3,36),(3,81),(4,36),(6,20),(8,16)]:
        k=isqrt(h)
        n=q*h
        # Do not run an oversized instance.
        assert steps+n*(n+1)//2+n*(2*k+q*ceil(h/k)+ceil(h/q)+2)<590000
        R,P=build(q,h,k)
        V=sum(map(len,R))
        steps+=V+n*(n+1)//2
        assert steps<590000
        u=max(Counter(i for r in R for i in r).values())
        assert all(len({i%h for i in r})==len(r) for r in R)
        assert len(P)==n
        assert all(len(p)<=q and sorted(i for j in p for i in R[j])==list(range(e)) for e,p in enumerate(P,1))
        d=h*(h+1)//2
        assert V>=d and V-d<=(q-1)*h*(k+ceil((q-1)*h/k)+ceil(h/k))
        assert ceil(h/q)<=u<=ceil(h/q)+2*k+ceil((q-1)*h/k)+ceil(h/k)
        print(q,h,k,u,V,V-d,round((V-d)/h**1.5,4),len(R),steps)
if __name__=='__main__':run()
