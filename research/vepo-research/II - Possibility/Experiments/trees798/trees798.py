from itertools import combinations_with_replacement
from heapq import heapify,heappop,heappush
from functools import lru_cache
from effect_spectrum import Budget
from math import prod

w=Budget()

def tri(k):return (k+2)*(k+1)//2 if k>=0 else 0

@lru_cache(None)
def local(a,b,W,d):
    w.charge('direct',(a+1)*(b+1))
    s=a+b
    forward=(a+1)*(b+1)
    reverse=sum(d-W+s<=i+j<=d for i in range(a+1) for j in range(b+1))
    formula=forward-sum(tri(s-r-1)-tri(a-r-2)-tri(b-r-2) for r in (d,W-d))
    assert formula==reverse
    return forward+reverse,reverse

def greedy(x,W,d):
    heap=list(x)
    heapify(heap)
    combined=reverse=cap=0
    while len(heap)>1:
        a=heappop(heap)
        b=heappop(heap)
        u,v=local(a,b,W,d)
        combined+=u
        reverse+=v
        if heap:cap+=min(a+b,d)+min(a+b,W-d)
        heappush(heap,a+b)
    fixed=2*(sum(a*b for i,a in enumerate(x) for b in x[:i])+len(x)-1+W)
    fixed+=sum(sum(tri(a-r-2) for a in x)-tri(W-r-1) for r in (d,W-d))
    assert combined==fixed+cap
    return combined,reverse

@lru_cache(None)
def solve(x,W,d):
    w.charge('states',1,2000000)
    if len(x)==1:return 0,0,1,1
    best=cheap=None
    total=count=0
    # All nonempty splits of labelled leaves with leaf 0 always on the left.
    for k in range(1,(1<<len(x))-1,2):
        w.charge('split',1)
        a=tuple(t for i,t in enumerate(x) if k>>i&1)
        b=tuple(t for i,t in enumerate(x) if not (k>>i&1))
        u,v=local(sum(a),sum(b),W,d)
        f,g,m,n=solve(a,W,d)
        h,i,s,t=solve(b,W,d)
        u+=f+h
        v+=g+i
        total+=n*t
        if best is None or u<best:best,count=u,0
        if u==best:count+=m*s
        if cheap is None or v<cheap:cheap=v
    return best,cheap,count,total

def main():
    first=None
    for n in range(2,8):
        for x in combinations_with_replacement(range(5),n):
            W=sum(x)
            for d in range(W+1):
                w.charge('live',1,1000000)
                u,v=greedy(x,W,d)
                best,cheap,count,total=solve(x,W,d)
                assert best==u and 1<=count<=total==prod(range(1,2*n-2,2))
                w['trees']+=total
                w['ties']+=count
                w['distinct']+=count<total
                if v>cheap:
                    w['reverse_loss']+=1
                    if first is None:first=x,d,v,cheap
    print('verified',dict(w),first)
if __name__=='__main__':main()
