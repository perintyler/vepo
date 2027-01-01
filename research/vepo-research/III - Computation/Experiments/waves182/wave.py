from root import priority
from trial_parts import E,W,D,seen
from collections import Counter
from math import isqrt
from random import Random
C=Counter()
assert all(len(r)<=1 for c,z,r in seen.values()) and max(max([0]+r) for c,z,r in seen.values())==2
def dispatch(A,prices):
    assert len(A)==len(prices)
    G=[priority(E,W,D,q) for q in prices]
    plan=[next(ctrl) for ctrl in G]
    n=len(A)
    cost=[0]*n
    files=[0]*n
    calls=0
    for t in range(6):
        batches={1:[],2:[],3:[]}
        for g,(i,J) in enumerate(plan):
            C['row']+=1
            assert C.total()<=5000000
            x,y=E[i]
            batches[(x in J)+2*(y in J)].append((g,i,J))
        results={}
        for rows in batches.values():
            if not rows:continue
            calls+=1
            for g,i,J in rows:
                results[g]=(A[g]>>i)&1
                if results[g]:
                    cost[g]+=sum(W[j] for j in J)-(len(J)-1)*D[i]
                    files[g]+=len(J)
        plan=[G[i].send(results[i]) for i in range(n)]
    assert plan==[None]*n
    extras=value=0
    hist=Counter()
    for i,L in enumerate(A):
        c,z,r=seen[L]
        e=files[i]-c-L.bit_count()
        assert 0<=e<=1 and e==sum(v>prices[i] for v in r)
        assert z-cost[i]==sum(r[:e])
        extras+=e
        value+=z-cost[i]
        hist.update(r)
    return hist,extras,value,calls
def batch(A,rand):
    M=len(A)
    S=M//2
    assert 2*S==M
    t=used=money=calls=waves=0
    known=Counter()
    sequence=[]
    while t<M:
        r=M-t
        n=min(max(t,1),max(r//4,1))
        if r<4 or S-used<n:
            n=r
            prices=[2]*n
        elif not t:prices=[0]*n
        else:
            j=2
            target=t
            while j and 2*known[j]<=target:
                target-=2*known[j]
                j-=1
            prices=[0 if j==0 else j-int(rand.randrange(2*known[j])<target) for g in range(n)]
        hist,y,v,k=dispatch(A[t:t+n],prices)
        known.update(hist)
        money+=v;calls+=k;used+=y;t+=n;waves+=1
        sequence.append(n)
        assert used<=S
    opt=2*min(known[2],S)+min(known[1],max(0,S-known[2]))
    assert money<=opt and calls<=18*waves
    return opt-money,waves,calls
def path(typ,rng):
    l=rng.choice([1,2]);r=rng.choice([1,2])
    return 3|((3 if typ=='H' else l)<<2)|((3 if typ=='U' else r)<<4)
rng=Random(181182)
for M in [16,64,256,1024,4096]:
    for style in ['balanced','rare','all','inactive','arbitrary']:
        runs=[]
        for _ in range(16):
            if style=='arbitrary':A=[rng.randrange(64) for _ in range(M)]
            else:
                n=isqrt(M)
                types={'balanced':'H'*(M//2)+'U'*(M//2),'rare':'H'*(M//2-n//2)+'U'*n+'Z'*(M//2-n//2),'all':'H'*M,'inactive':'Z'*M}[style]
                A=[path(k,rng) for k in types]
            rng.shuffle(A)
            runs.append(batch(A,rng))
        print(M,style,[(sum(x),max(x)) for x in zip(*runs)],C,flush=True)

