from itertools import combinations,permutations
from functools import lru_cache
ops=0
def step(n=1):
    global ops
    assert ops+n<=355000
    ops+=n
def chain_cover(P):
    best=[[i] for i in range(len(P))]
    def rec(i,parts):
        nonlocal best
        if len(parts)>=len(best):return
        if i==len(P):
            best=parts
            return
        for j,c in enumerate(parts):
            if P[i]>>c[-1]&1:
                rec(i+1,parts[:j]+[c+[i]]+parts[j+1:])
        rec(i+1,parts+[[i]])
    rec(0,[])
    return best
def visit(P,required):
    mask=0
    states={0}
    for cut in required+[(1<<len(P))-1]:
        assert mask&cut==mask
        for i,p in enumerate(P):
            if cut>>i&1 and not mask>>i&1:
                assert p&mask==p
                mask|=1<<i
                states.add(mask)
    return states
def build(P,k):
    n=len(P)
    chains=chain_cover(P)
    r=min(len(chains),k//2)
    states=set()
    histories=set()
    for dual in (0,1):
        generators=[x|(1<<i) for i,x in enumerate(P)]
        if dual:
            generators=[sum(1<<j for j,g in enumerate(generators) if g>>i&1) for i in range(n)]
        for c in chains:
            for j in range(r):
                for fixed in combinations(range(n),j):
                    step()
                    f=0
                    for i in fixed:f|=generators[i]
                    cuts=[f|generators[i] for i in c]
                    if dual:cuts=[(1<<n)-1-i for i in reversed(cuts)]
                    history=visit(P,cuts)
                    states|=history
                    histories.add(tuple(sorted(history)))
    ideals=[m for m in range(1<<n) if all(p&m==p for i,p in enumerate(P) if m>>i&1)]
    for S in combinations(range(n),k):
        step()
        scope=sum(1<<i for i in S)
        assert {i&scope for i in ideals}=={i&scope for i in states}
    return len(chains),len(histories)
for n in range(2,6):
    pairs=list(combinations(range(n),2))
    orders=set()
    for z in range(1<<len(pairs)):
        step()
        P=[0]*n
        for a,(i,j) in enumerate(pairs):
            if z>>a&1:P[j]|=P[i]|(1<<i)
        orders.add(tuple(P))
    for k in range(2,n+1):
        records=[build(P,k) for P in sorted(orders)]
        print(n,k,len(records),max(y for x,y in records),ops)
