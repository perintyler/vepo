"""Fixed-budget, one-short, and balanced-arity controls."""
from antichain_control import query
from math import isqrt
from itertools import combinations,product

def price(d,m,q):
    return m+(m*d+(m-q if q<m-1 else 0))//(m-1)+1

def witness(d,m,q,drop):
    j = price(d,m,q)-m-drop
    g = {200+i:[199+i if i else 0] for i in range(j)}
    w = list(range(200+j,200+j+m))
    head = 199+j
    relay = q<m-1
    if relay:
        g[head].append(1)
    for i,x in enumerate(w[:-1]):
        g[x] = [head,1] if i<q-relay else [head]
    g[w[-1]] = [0]
    assert sum(len(set(t))>1 for t in g.values())==q
    assert query(d,g,w)==(w,0 if drop else 2,0)

def tiny():
    count = 0
    labels=(0,1,10,11,12)
    for masks in product(range(4),range(8),range(16)):
        extra = {x:[y for j,y in enumerate(labels[:i+2]) if z&(1<<j)]
                 for i,(x,z) in enumerate(zip(labels[2:],masks))}
        q=sum(len(set(t))>1 for t in extra.values())
        for k in range(2,6):
            for w in combinations(labels,k):
                v,a,b = query(1,extra,w)
                if a!=b:
                    assert q and len(extra)>=price(1,len(v),q)
                count += 1
    return count

if __name__=="__main__":
    print("tiny",tiny())
    count=0
    for d in range(1,16):
        for m in range(2,14):
            for q in range(1,m):
                for drop in (0,1):
                    witness(d,m,q,drop)
                    count+=1
    print("fan and relay with one-short controls",count)
    for d in range(1,129):
        best=d+2+isqrt(4*(d+1)-1)
        assert min(price(d,m,m-1) for m in range(2,d+4))==best
        assert min(price(d,m,1) for m in range(2,d+4))==best+(d>=3)
    print("128 optimized thresholds checked")
