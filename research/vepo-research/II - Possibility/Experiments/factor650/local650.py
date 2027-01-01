from fixed648 import unit,threats,ok
from search649 import *

def bounds(A,B,K,M,shared,w,upper):
    w.charge('prices',len(K))
    paths=set()
    size=0
    exact=True
    for p,r,n in K:
        off=any(-t in A for t in r)
        if upper:
            if M.isdisjoint(scope(r)):continue
            active=not any(-t in A for t in toggled(r,M))
            if active and any(t not in B for t in r):exact=False
            if off and not active:continue
        else:
            if not ((off and all(t in B for t in r)) or
                    (all(t in A for t in r) and any(-t in B for t in r))):continue
        paths.add(p)
        size+=n
    return exact,(len(M),len(paths-shared),size,frozenset(paths&shared))


def hybrid(F,G,D,K,w,shared):
    if len(G)>10:raise OverflowError("guards")
    if any(n<0 for _,_,n in K):raise ValueError("negative bytes")
    plan={}
    post=F+G
    for bits in product([False,True],repeat=len(G)):
        bad=tuple(g for g,b in zip(G,bits) if b)
        C=F+[c for c in G if c not in bad]
        base={-t for c in bad for t in c}
        X=unit(C,base,w)
        if X is None:continue
        neg={abs(t):-t for t in base}
        safe=[]
        keep=set()
        def inspect(A,B):
            M=frozenset(abs(t) for t in A if -t in B)
            w.charge("inspect",len(post)+len(D))
            exact,upper=bounds(A,B,K,M,shared,w,True)
            test=list(threats(post,D,M))
            if not exact:
                for p,r,n in K:
                    if not M.isdisjoint(scope(r)) and any(t not in B for t in r):
                        test.append(('chunk',toggled(r,M),tuple(-t for t in r)))
            if len(test)>4096:raise OverflowError('lanes per batch')
            w.charge('checks',len(test),200000)
            blocked=refuted(C+[(t,) for t in A],[pins for _,pins,_ in test],w)
            problems=[t for t,b in zip(test,blocked) if not b]
            if not any(k!='chunk' for k,_,_ in problems):safe.append(upper) if A is X else None
            return M,problems

        def follow(A,B,prepared=None,depth=0):
            if depth>80:raise OverflowError("depth")
            w.charge('states',1,200000)
            w['depth']=max(w['depth'],depth)
            M=frozenset(abs(t) for t in A if -t in B)
            w.charge('cells',len(M)+len(bad),2000000)
            _,lo=bounds(A,B,K,M,shared,w,False)
            w.charge('dom',len(safe))
            if any(hi[:3]!=lo[:3] and ok(hi,lo) for hi in safe):
                w['strict']+=1
                return
            keep.add(M)
            if any(ok(hi,lo) for hi in safe):
                w['pruned']+=1
                return
            S,problems=prepared if prepared is not None else inspect(A,B)
            assert S==M
            for kind,pins,row in problems:
                if kind=='lost':continue
                U=unit(C,A|set(pins),w)
                if U is None:continue
                for t in row:
                    if abs(t) in M or -t in B:continue
                    Y=unit(post,B|{t},w)
                    if Y is None:continue
                    assert -t in U and t in Y
                    w[kind]+=1
                    follow(U,Y,None,depth+1)

        start=[]
        for H in sorted(transversals(bad,w),key=lambda s:(len(s),sorted(s))):
            Y=unit(post,{neg[i] for i in H},w,X)
            if Y is None:continue
            roots=inspect(X,Y)
            assert H<=roots[0]
            start.append((Y,roots))
        for Y,roots in start:follow(X,Y,roots)
        plan[bad]=keep
    return plan


