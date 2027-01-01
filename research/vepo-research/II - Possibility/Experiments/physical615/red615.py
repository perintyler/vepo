from gc615 import *
from collections import deque,Counter
def refute(C,assumptions,w):
    m=len(assumptions)
    if not m:return []
    U=(1<<m)-1
    known=defaultdict(int)
    known[TRUE]=U
    for i,T in enumerate(assumptions):
        for t in T:known[t]|=1<<i
    bad=0
    for t in list(known):bad|=known[t]&known[-t]
    at=defaultdict(list)
    for k,c in enumerate(C):
        for t in c:at[-t].append(k)
    pending=deque(range(len(C)))
    waiting=set(pending)
    while pending:
        j=pending.popleft()
        waiting.remove(j)
        row=C[j]
        w.charge('lanes',len(row)*((m+63)//64))
        pre=[U^bad]
        for t in row:pre.append(pre[-1]&known[-t])
        bad|=pre.pop()
        suffix=U^bad
        for t,p in zip(reversed(row),reversed(pre)):
            z=suffix&p&~known[t]
            suffix&=known[-t]
            if z:
                bad|=z&known[-t]
                known[t]|=z
                for k in at[t]:
                    if k not in waiting:
                        pending.append(k)
                        waiting.add(k)
    return [bool(bad>>i&1) for i in range(m)]

def reduce(C,D,w):
    C=sorted({tuple(sorted(set(c))) for c in C},key=lambda c:(len(c),c),reverse=True)
    kept=[]
    for k in range(0,len(C),128):
        group=C[k:k+128]
        dis=refute(kept+C[k+128:],[tuple(-t for t in c) for c in group],w)
        kept.extend(c for c,b in zip(group,dis,strict=True) if not b)
    positive=refute(kept,[(a,-b) for a,b in D],w)
    negative=refute(kept,[(-a,b) for a,b in D],w)
    never=refute(kept,D,w)
    terms=[(-TRUE,) if z else (a,) if r else (b,) if s else (a,b)
           for (a,b),r,s,z in zip(D,positive,negative,never)]
    print('simplified',len(C),len(kept),Counter(map(len,terms)),dict(w))
    return kept,terms
def solve(data,rewards,on=(),off=(),price=True):
    V,C,H,L,N,K,n=data
    rows=C+[(t,) for j in sorted(on) for t in H[j]]+[tuple(-t for t in H[j]) for j in sorted(off)]
    W=[n*rewards.get(i,0)+(b*(2*v-n) if price else 0) for i,(_,_,r,g,b,v) in enumerate(K)]
    base=sum(b*v for _,_,r,g,b,v in K) if price else 0
    w=Work()
    try:
        cores,terms=reduce(rows,[tuple(t[2:4]) for t in K],w)
        score,x=maximize(V,cores,terms,W,w)
        def sign(t):return (abs(t)==TRUE or x[abs(t)])==(t>0)
        assert all(any(sign(t) for t in c) for c in rows)
        active={i for i,(_,_,r,g,b,v) in enumerate(K) if sign(r) and sign(g)}
        raw=sum(b*(n-v if i in active else v) for i,(_,_,_,_,b,v) in enumerate(K))
        assert (raw if price else 0)-n*sum(rewards.get(j,0) for j in active)==base-score
        assert set(on)<=active and active.isdisjoint(off)
        print('solution',len(active&set(H)),len(active&L),len(active&N),raw/n,(base-score)/n)
        return base-score,raw,x
    finally:print('work',dict(w))
if __name__=='__main__':solve(instance(),{})
