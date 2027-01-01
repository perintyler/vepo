from event642 import *
from caller_projection import Projection,refine
from caller_frontier import Frontier,tree_order
from random import Random
def shared(x,y,w):
    assert x.order==y.order
    @cache
    def count(a,b):
        if not a or not b:return 0
        if a==1:
            assert b==1
            return 1
        w.charge('common',1,200000)
        i,l,h=x.dag.nodes[a]
        j,s,t=y.dag.nodes[b]
        assert i==j
        return count(l,s)+count(h,t)
    a,b=x.root,y.root
    n=count(a,b)
    val=0
    if n:
        for bit in x.order:
            _,l,h=x.dag.nodes[a]
            _,s,t=y.dag.nodes[b]
            if count(l,s):a,b=l,s
            else:a,b=h,t;val|=bit
        assert a==b==1
        x.rank(val);y.rank(val)
    count.cache_clear()
    return n,val
def solve(V,F,R,D,rev=False):
    a=Projection(V,F,D)
    b=Projection(V,F+R,D)
    L,W,A,B=refine(a,b)
    w=Work()
    O=tree_order(W,A+B,w)
    if rev:O=O[::-1]
    wa,wb=Work(),Work()
    x=Frontier(O,A,wa)
    y=Frontier(O,B,wb)
    n,v=shared(x,y,w)
    ids={j for j,i in L.items() if v&i}
    if n:
        z=b.witness(ids,w)
        assert valid(z,F+R) and labels(z,D)==ids
    return (x.total,y.total,n),ids,(dict(a.work),dict(b.work),dict(w),dict(wa),dict(wb))
def tiny():
    D={0:(1,TRUE)}
    assert solve([1,2],[],[(2,)],D)[0]==(1,1,1)
    assert solve([1,2],[],[(-1,)],D)[0]==(1,1,0)
    rng=Random(643)
    def lit():return rng.choice([1,-1])*rng.randrange(1,7)
    def row():
        return tuple(set(lit() for _ in range(rng.randrange(1,4))))
    X=[dict(enumerate(v,1)) for v in product([False,True],repeat=6)]
    n=0
    for _ in range(800):
        F=[row() for _ in range(5)]
        R=[row() for _ in range(3)]
        D={j:(lit(),lit()) for j in range(6)}
        def maxima(C):
            masks={frozenset(labels(x,D)) for x in X if valid(x,C)}
            return {s for s in masks if not any(s<t for t in masks)}
        A=maxima(F)
        B=maxima(F+R)
        if not B:continue
        n+=1
        expected=len(A),len(B),len(A&B)
        for rev in [False,True]:
            got,S,_=solve(X[0].keys(),F,R,D,rev)
            assert got==expected and (not got[2] or S in A&B)
    print('tiny',n)
def real():
    baselines={tuple(map(int,z.split()[1:3])):list(map(int,z.split()[4:6])) for z in (Path(__file__).parent.parent/'windows635/fixed.log').read_text().splitlines() if z.startswith('front ')}
    for p,V,F,G,D in each():
        if p[0]!=16:continue
        R,free,c=event(F,G,D,Work())
        control=None
        for rev in [False,True]:
            try:
                gc.collect()
                res,S,w=solve(V,F,R,D,rev)
                assert res[0]==baselines[p[:2]][p[-1]]
                assert control is None or control==res
                control=res
                print('result',p,rev,res,res[2]/res[0],len(S))
                print('work',p,rev,w)
            except OverflowError as exc:print('limit',p,rev,str(exc))
if __name__=='__main__':
    tiny()
    real()
