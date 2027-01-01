from sparse606 import *
from caller_rewards import maximize,CutWork
from math import prod
def subsets(m):
    x=m
    while True:
        yield x
        if not x:return
        x=(x-1)&m

def fixed(B,bad):
    @cache
    def length(A):
        if not bad[A]:return 0,[]
        val,order=min((t,[i]+L) for i in bits(B&~A) for t,L in [length(A|1<<i)])
        return bad[A]+val,order
    val,O=length(0)
    length.cache_clear()
    return val+1,O

def adaptive(F,B,w):
    bad=Counter()
    invalid=set()
    for A in subsets(B):
        for x,G in slices(F,A,w):
            w.charge('classify',1,200000)
            if any(a<0 for a in G.values()):
                invalid.add((A,x))
                bad[A]+=1
    assert not bad[B]
    @cache
    def solve(A,x):
        w.charge('states',1,200000)
        if (A,x) not in invalid:return 1,0,0,-1
        options=[]
        for i in bits(B&~A):
            a,d,h,_=solve(A|1<<i,x)
            b,e,k,_=solve(A|1<<i,x|1<<i)
            options.append((a+b,1+max(d,e),1+max(k,h),i))
        a,d,_,i=min(options)
        return a,d,min(t[2] for t in options),i
    def leaves(A,x):
        i=solve(A,x)[3]
        if i<0:
            yield A,x
            return
        yield from leaves(A|1<<i,x)
        yield from leaves(A|1<<i,x|1<<i)
    v=solve(0,0)
    L=list(leaves(0,0))
    assert len(L)==v[0]
    solve.cache_clear()
    return v,L,bad

def build(dag,Q,B,F,w,D):
    totalbad=[]
    groups=[]
    for S,J in factors(dag,Q):
        K={m:a for m,a in F.items() if m&S}
        assert all(m&~S==0 for m in K)
        V,L,bad=adaptive(K,B&S,w)
        if S&B:
            totalbad.append((S&B,bad))
            t,O=fixed(B&S,bad)
            print('split',S.bit_count(),V[:3],D[V[3]],t,[D[i] for i in O])
        tables=[]
        for A,x in L:
            G=project(K,A,x,w)
            r=sum(a for m,a in K.items() if m&x)
            tables.append((A,x,r,{frozenset(bits(m)):a for m,a in G.items()}))
        groups.append((S,tables))
    assert sum(S for S,b in totalbad)==B
    bad={A:(1<<A.bit_count())-prod((1<<(A&S).bit_count())-v[A&S] for S,v in totalbad) for A in subsets(B)}
    t,O=fixed(B,bad)
    print('global',prod(len(L) for S,L in groups),t,[D[i] for i in O])
    return groups
def network(groups,n,r,m,flow):
    selected=0
    score=0
    free=(1<<n)-1
    for S,L in groups:
        best=None
        free^=S
        for A,x,c,terms in L:
            if m&A&~x:continue
            ids=set(bits(S&~A))
            if ids:
                v,y=maximize(ids,terms,r,set(bits(m&S&~A)),1,flow)
            else:v,y=0,set()
            case=c-sum(r[i] for i in bits(x))-v,x|sum(1<<i for i in y)
            if best is None or case<best:best=case
        score+=best[0]
        selected|=best[1]
    return score-sum(r[i] for i in bits(free)),selected|free
def main():
    p,D,dag,b,Q,ix=read()
    w=Work()
    c,F=expand(dag,Q,w)
    B=sum(1<<D.index(j) for j in [238,240,747,367,1591,1601,1605,635,336,341])
    G=build(dag,Q,B,F,w,D)
    print('work',dict(w))
    s=Scalar(dag,Q,b,Work())
    flow=CutWork()
    rng=Random(607)
    R=[p.chunks[j][4]*p.a.total for j in D]
    for k in range(25):
        r=R if k==0 else [v*rng.randrange(5) for v in R]
        m=0 if k<10 else rng.getrandbits(len(D))
        a,x=network(G,len(D),dict(enumerate(r)),m,flow)
        v,y=s.choose(r,m)
        assert x&m==m and a+b+c==v==s.evaluate(x)-sum(r[i] for i in bits(x))
        if k==0:print('unit',x==y,flow)
    print('checked',k+1,flow)
if __name__=='__main__':main()
