from audit671 import *
from repair_rules import scope
from functools import reduce
from operator import or_

def pack(tests,w):
    # A test (label, signed conjunction) asks whether some mask realizes it.
    n=len(tests)
    if n>20000:raise OverflowError("tests")
    width=(n+63)//64
    allbits=(1<<n)-1
    w.charge('memo',len(set(t for label,q in tests for t in q))*width,2000000)
    events=defaultdict(int)
    positive=set()
    for j,(label,q) in enumerate(tests):
        for t in q:
            if t>0:positive.add(t)
            events[t]|=1<<j
    w.charge('packing',width*sum(1+len(q) for label,q in tests))
    return tests,n,width,allbits,events,positive

def matches(roots,packaged,w):
    tests,n,width,allbits,events,positive=packaged
    memo={}
    def exclude(mask,terms):
        for t in terms:
            w.charge('lanes',width)
            mask&=~events.get(t,0)
        return mask
    def visit(a,depth):
        if depth>400:raise OverflowError("plan depth")
        key=id(a)
        if key in memo:return memo[key]
        w.charge('visits',1,200000)
        kids=[visit(b,depth+1) for b in a.children]
        U=set().union(*(S for S,m in kids))
        assert a.fixed.isdisjoint(U)
        w.charge('lanes',width*len(kids))
        if a.alternative:
            mask=0
            for S,m in kids:
                w.charge('padding',len(U))
                mask|=exclude(m,U-S)
        else:
            assert sum(len(S) for S,m in kids)==len(U)
            mask=allbits
            for S,m in kids:mask&=m
        mask=exclude(mask,(-i for i in a.fixed))
        U.update(a.fixed)
        w.charge('support',len(U),2000000)
        w.charge('memo',width,2000000)
        memo[key]=(U,mask)
        return U,mask
    accept=0
    support=set()
    for a in roots:
        U,m=visit(a,0)
        support.update(U)
        accept|=exclude(m,positive-U)
    del visit
    w.charge('unpack',width*n)
    return {lab for i,(lab,q) in enumerate(tests) if accept>>i&1},support

def refine(x,B,F,D,K,w):
    H,C,I=set(),{},set()
    obs={i:q for i,(p,q,n) in enumerate(K)}
    trace=[]
    tests=[]
    def event(label,q,tests):
        q=set(q)-{TRUE}
        if -TRUE in q or any(-t in q for t in q):return
        tests.append((label,tuple(-abs(t) if holds(x,t) else abs(t) for t in q)))
    for r in sorted(F):event((0,r),[-t for t in r],tests)
    for kind,d in [(1,D),(2,obs)]:
        for j,q in d.items():
            if all(holds(x,t) for t in q):
                for t in q:event((kind,j),[-t],tests)
            else:event((kind,j),q,tests)
    packed=pack(tests,w)
    for step in range(64):
        ix=LiftFront(x,H,C,[K[i] for i in sorted(I)])
        for key,n in ix.work.items():w.charge(key,n,{'states':200000,'terms':200000,'cells':2000000}.get(key,40000000))
        size=sum(plan.count for plan in ix.plans.values())
        trace.append((len(H),len(C),len(I),size))
        bad,U=matches(ix.plans.values(),packed,w)
        h,call,cost=({j for k,j in bad if k==kind} for kind in range(3))
        assert h.isdisjoint(H) and call.isdisjoint(C)
        if h or call or cost-I:
            H.update(h)
            C.update({j:D[j] for j in call})
            I.update(cost)
            continue
        R=set().union(*(scope(r) for r in [*H,*C.values(),*(obs[i] for i in I)]))
        assert U&x.keys()<=R
        G=set(B)
        def add(r):
            w.charge('guard',len(r))
            s=set(r)-{-TRUE}
            if TRUE not in s and not any(-i in s for i in s):
                assert s
                G.add(tuple(sorted(s)))
                if len(G)>20000:raise OverflowError('rows')
        for i in R:add((i if x[i] else -i,))
        post=set(F)
        for d,kept in ((D,C),(obs,I)):
            for j,q in d.items():
                if j not in kept and not U.isdisjoint(scope(q)):
                    r=tuple(-t for t in q)
                    add(r)
                    post.add(r)
        tests=[]
        for r in sorted(post):
            outer=tuple(t for t in r if abs(t) not in R)
            event(outer,[-t for t in r if abs(t) in R],tests)
        failed,_=matches(ix.plans.values(),pack(tests,w),w)
        for r in failed:add(r)
        assert valid(x,G)
        return ix,R,G,trace
    raise OverflowError('rounds')

