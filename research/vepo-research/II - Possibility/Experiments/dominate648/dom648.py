from data647 import data
from collections import defaultdict,Counter
from itertools import product
from order_blocks import Work
from price_pruning import refuted,TRUE
from preference_cores import simplify_units
from repair_relation import transversals
from repair_rules import scope,toggle,toggled,valid,labels

def unit(F,signs,w,probe=()):
    if any(-t in signs for t in signs):return None
    state=simplify_units(F+[(t,) for t in signs],w)
    if state is None:return None
    fixed,R=state
    fixed=fixed|{TRUE}
    tests=[t for t in probe if t not in fixed and -t not in fixed]
    fixed.update(-t for t,b in zip(tests,refuted(R,[(t,) for t in tests],w)) if b)
    return fixed

def ok(a,b):return all(i<=j for i,j in zip(a,b))
def cost(K,x,changes):
    y=toggle(x,changes)
    delta=[(p,b) for p,r,b in K if valid(x,[(t,) for t in r])!=valid(y,[(t,) for t in r])]
    return len(changes),len({p for p,b in delta}),sum(b for p,b in delta)

def lower(C,X,Y,K,w,bonus):
    w.charge('bounds',len(K)+len(X)+len(Y))
    m=sum(-t in Y for t in X)
    changed=set()
    length=0
    future=defaultdict(int)
    for p,r,b in K:
        off1=any(-t in X for t in r)
        off2=any(-t in Y for t in r)
        if (off1 and all(t in Y for t in r)) or (off2 and all(t in X for t in r)):
            changed.add(p)
            length+=b
        elif bonus and off2 and not off1:
            un=set(r)-X
            if len(un)==1:
                t,=un
                future[t]=max(future[t],b)
    best=0
    if future:
        for row in C:
            w.charge('bonuses',len(row))
            if not X.isdisjoint(row):continue
            active=[t for t in row if -t not in X]
            assert active
            best=max(best,min(future.get(t,0) for t in active))
    return m,len(changed),length+best

def threats(C,D,M):
    for row in C:
        if not M.isdisjoint(scope(row)):
            yield 'hard',tuple(-t for t in toggled(row,M)),row
    for pair in D.values():
        if not M.isdisjoint(scope(pair)):
            yield 'lost',tuple(pair),pair
            yield 'new',toggled(pair,M),tuple(-t for t in pair)

def minima(C,D,K,X,Y,w):
    M=frozenset(abs(t) for t in X if -t in Y)
    w.charge('scan',len(K)+len(C)+len(D))
    allowed=True
    paths=set()
    size=0
    for p,r,n in K:
        if M.isdisjoint(scope(r)):continue
        before=not any(-t in X for t in r)
        after=not any(-t in X for t in toggled(r,M))
        if after and any(t not in Y for t in r):allowed=False
        if before or after:
            paths.add(p)
            size+=n
    return M,allowed,(len(M),len(paths),size)

class Unknown(Exception):pass

def region(F,G,D,K,bad,w,probes=True,refine=True,bonus=True):
    C=F+[c for c in G if c not in bad]
    base={-u for c in bad for u in c}
    X=unit(C,base,w)
    if X is None:return None
    post=F+G
    w['regions']+=1
    neg={abs(t):-t for t in base}
    choices=[]
    safe=[]
    for H in sorted(transversals(bad,w),key=lambda h:(len(h),sorted(h))):
        w.charge('cases',1,200000)
        hit={neg[i] for i in H}
        Y=unit(post,hit,w,X if probes else ())
        if Y is None:continue
        M,exact,upper=minima(post,D,K,X,Y,w)
        assert H<=M
        test=list(threats(post,D,M))
        w.charge('checks',len(test),200000)
        failed=refuted(C+[(t,) for t in base],[pins for _,pins,_ in test],w)
        problems=[b for b,r in zip(test,failed) if not r]
        choices.append((M,exact,upper,Y,problems))
        if not problems:safe.append(upper)
    def covered(x,y,extra):
        lo=lower(C,x,y,K,w,extra)
        return any(ok(z,lo) for z in safe)
    keep=[]
    for M,exact,upper,Y,problems in choices:
        if covered(X,Y,False):
            if not problems:keep.append(M)
            w['simple']+=1
            continue
        if not exact:raise Unknown(('activation',bad,sorted(M)))
        if problems and not refine:raise Unknown(('failure',bad,sorted(M)))
        for kind,pins,row in problems:
            A=unit(C,base|set(pins),w)
            if A is None:continue
            w['refinements']+=1
            for t in row:
                B=unit(post,Y|{t},w)
                if B is None:continue
                if kind=='lost' and any(-u in B for u in row):continue
                if not covered(A,B,bonus):
                    raise Unknown(('uncovered',bad,sorted(M),kind,pins,t,lower(C,A,B,K,w,bonus),safe))
        keep.append(M)
    if not keep:raise Unknown(("no feasible basis",bad))
    return keep
def compile_all(F,G,D,K,w,**kw):
    if len(G)>10:raise Unknown('guards')
    plan={}
    for pattern in product([False,True],repeat=len(G)):
        bad=tuple(c for flag,c in zip(pattern,G) if flag)
        out=region(F,G,D,K,bad,w,**kw)
        if out:plan[bad]=out
    return plan
def query(F,G,D,K,plan,x):
    assert valid(x,F)
    bad=tuple(g for g in G if not valid(x,[g]))
    vals={}
    for M in plan[bad]:
        y=toggle(x,M)
        if valid(y,F+G) and labels(x,D)==labels(y,D):
            vals[cost(K,x,M)]=M
    assert vals
    return {k:v for k,v in vals.items() if not any(z!=k and ok(z,k) for z in vals)}
def run():
    for p,V,F,G,D,chunks in data():
        K=[(path,(r,g),b) for path,j,r,g,b,_ in chunks]
        w=Work()
        try:
            plan=compile_all(F,G,D,K,w)
            print('certified',p,len(plan),sum(map(len,plan.values())),max(map(len,plan.values())))
        except (Unknown,OverflowError) as e:print('unknown',p,e)
        print('work',p,dict(w))
if __name__=='__main__':run()
