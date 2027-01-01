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
def sparse(A,s,rng):
    M=len(A)
    assert 0<2*s<=M
    t=(M+s-1)//s
    hist,u,value,calls=dispatch(A[:t],[2]*t)
    assert u==value==0
    waves=1;stages=1
    while t<M:
        r=M-t
        n=min(t,r//2)
        chunk=s*r//(4*M)
        if chunk==0 or s-u<chunk:
            hh,y,v,k=dispatch(A[t:],[2]*r)
            assert y==v==0
            hist.update(hh);calls+=k;waves+=1
            break
        stages+=1
        j=2;target=t*s
        while j and M*hist[j]<=target:
            target-=M*hist[j];j-=1
        prices=[j-int(rng.randrange(M*hist[j])<target) if j else 0 for i in range(n)]
        end=t+n
        while t<end:
            z=min(chunk,end-t)
            if s-u<z:break
            hh,y,v,k=dispatch(A[t:t+z],prices[t+n-end:t+n-end+z])
            hist.update(hh);u+=y;value+=v;calls+=k;waves+=1
            assert u<=s
            t+=z
        if t<end:
            hh,y,v,k=dispatch(A[t:],[2]*(M-t))
            assert y==v==0
            hist.update(hh);calls+=k;waves+=1
            break
    opt=2*min(hist[2],s)+min(hist[1],max(0,s-hist[2]))
    assert value<=opt and calls<=18*waves
    return opt-value,stages,waves,calls
def path(typ,rng):
    l=rng.choice([1,2]);r=rng.choice([1,2])
    return 3|((3 if typ=='H' else l)<<2)|((3 if typ=='U' else r)<<4)
rng=Random(20261219)
for M,s in [(256,16),(1024,32),(4096,64),(4096,256),(4096,1024)]:
    for style in ('rare','dense','manylow','none'):
        sample=[]
        for _ in range(10):
            n=isqrt(s)
            groups={'rare':'H'*(s-n//2)+'U'*n+'Z'*(M-s-n+n//2),
                    'dense':'H'*(M//2)+'U'*(M//2),
                    'manylow':'H'*(s//2)+'U'*(M-s//2),
                    'none':'Z'*M}[style]
            A=[path(g,rng) for g in groups]
            rng.shuffle(A)
            assert len(A)==M
            sample.append(sparse(A,s,rng))
        print(M,s,style,[(sum(z),max(z)) for z in zip(*sample)],C,flush=True)

