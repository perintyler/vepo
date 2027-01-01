from verify698 import *
from random import Random
from collections import Counter
class Index:
    def __init__(self,p,x,doc,U,opts,Z):
        self.p=p
        self.x=x
        self.U=sorted(U)
        self.opts=opts
        self.keys=[opts[i][1] for i in self.U]
        self.local=list(subsets(A))[:-1]
        self.payload=list(subsets(P))
        self.size=71<<len(U)
    def fields(self,k):
        if type(k)!=int or not (0<=k<self.size):raise ValueError
        bits,code=divmod(k,71)
        I={i for j,i in enumerate(self.U) if bits>>j&1}
        if code<7:return I,self.local[code],frozenset()
        return I,A,self.payload[code-7]
    def representative(self,k):
        I,B,T=self.fields(k)
        return toggle(self.x,I|B|T)
    def select(self,k,w):
        I,B,T=self.fields(k)
        p=self.p
        common={self.opts[i][1] for i in I}|{i+39 for i in B}
        w.charge('decode',len(self.U)+9)
        out=set()
        for off in [False,True] if B==A else [False]:
            R=frozenset(common|({331,343}|{i+39 for i in T} if off else set()))
            w.charge('bill',len(R))
            paths=len({p.chunks[j][0] for j in R})
            size=sum(p.chunks[j][2] for j in R)
            for c,d,m in p.records[int(off):]:
                w.charge('append',len(d)+len(R)+3)
                out.add(((c[0]+paths,c[1]+size,c[2]+len(I)+(2 if off else len(B))),d|R))
        return frozenset(out)
    def rank(self,result,w):
        tags=set().union(*(d for c,d in result))
        w.charge('decode',len(self.keys)+9+sum(len(d) for c,d in result))
        bits=sum(1<<j for j,t in enumerate(self.keys) if t in tags)
        B={i for i in A if i+39 in tags}
        T={i for i in P if i+39 in tags}
        code=self.local.index(B) if B!=A else 7+self.payload.index(T)
        k=bits*71+code
        if self.select(k,w)!=result:raise ValueError
        return k
def check_signatures(ix):
    w=Work()
    seen=Counter()
    for B in subsets(A):
        for T in subsets(P):
            tags={i+39 for i in B|T}
            group=set()
            for flip in [B,H]:
                z=frozenset({i+39 for i in B}|({331,343}|{i+39 for i in T} if flip==H else set()))
                for c,d,m in ix.p.records:
                    cost=(c[0]+len({ix.p.chunks[j][0] for j in z}),c[1]+sum(ix.p.chunks[j][2] for j in z),c[2]+len(flip))
                    group.add((cost,d|z))
            result=frozenset((c,d) for c,d in group if not any(c!=e and all(i<=j for i,j in zip(e,c)) for e,_ in group))
            seen[ix.rank(result,w)]+=1
    print('local',ix.size,len(seen),Counter(seen.values()),dict(w))
    assert len(seen)==71
    # Exact projection to final image signatures. Reverted IDs cancel.
    pairs=set()
    frontiers=set()
    subs=[i for i in ix.U if ix.opts[i][0]!=ix.opts[i][1]]
    assert len(subs)==6
    for I in subsets(subs):
        changed={t for i in I for t in ix.opts[i][:2]}
        for T in subsets(P):
            for extra in [False,True]:
                o={frozenset(changed|{i+39 for i in T}|d) for c,d,m in ix.p.records}
                if extra:o.update(frozenset(changed|{331,343}|d) for c,d,m in ix.p.records[1:])
                pairs.update(o)
                frontiers.add(frozenset(o))
    print('final',len(pairs),len(frontiers))
    assert len(pairs)==64*(3*64+2) and len(frontiers)==64*64*2
def test(ix):
    check_signatures(ix)
    rng=Random(698)
    w,r,baseline=Work(),Work(),Work()
    qs=[0,6,7,70,ix.size-1]+[rng.randrange(ix.size) for _ in range(43)]
    cache={}
    for k in qs:
        goal=ix.select(k,w)
        assert ix.rank(goal,r)==k
        if k not in cache:
            x=ix.representative(k)
            solver=ImageFront(x,ix.p.base,ix.p.final,ix.p.callers,ix.p.chunks)
            cache[k]=frozenset(solver.effects())
            for t,n in solver.work.items():baseline.charge(t,n)
        assert cache[k]==goal
        print("rank",k,len(goal),min(c for c,d in goal))
    print('work',len(cache),dict(w),dict(r),dict(baseline))
    for k in [-1,True,ix.size]:
        try:ix.select(k,w)
        except ValueError:pass
        else:raise AssertionError
    try:ix.rank(frozenset(list(goal)[:-1]),r)
    except ValueError:pass
    else:raise AssertionError
if __name__=='__main__':
    args=join()
    verify(*args)
    test(Index(*args))
