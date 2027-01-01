from reduce664 import *
def determined(base,hidden,w):
    def copy(t):return t if abs(t) not in hidden else t+(10000 if t>0 else -10000)
    rows=sorted(base|{tuple(map(copy,r)) for r in base})
    q=[(t,-copy(t)) for t in sorted(hidden)]
    ok=refuted(rows,q,w)
    return {t for (t,_),b in zip(q,ok,strict=True) if b}
def quotient(p,V,B,T,D):
    U,F,M=encode(V,B,D)
    w=Work()
    rep=implications(U,F,w)
    base=simplify(F,rep)
    extra=simplify(T,rep)-base
    seen={abs(rep[i]) for i in U-V}-{TRUE}
    hidden={abs(rep[i]) for i in U}-{TRUE}-seen
    z=determined(base,hidden,w)
    print('determined',p,len(z),sorted(z)[:24])
    seen|=z
    hidden-=z
    print('reps',p,len(U),len(hidden),len(U-V),len(seen),len(base),len(extra),dict(w))
    try:
        pending,R,_=eliminate(hidden,sorted(base|extra),w,1000000)
        if pending:raise ValueError(len(pending))
        assert all(abs(t) in seen for r in R for t in r)
    except (OverflowError,ValueError) as exc:
        print('unknown',p,repr(exc),dict(w))
        return
    print('project',p,len(R),Counter(map(len,R)),dict(w))
    s=Work()
    miss=[]
    for i in range(0,len(R),1024):
        rows=R[i:i+1024]
        proofs=refuted(sorted(base),[tuple(-t for t in r) for r in rows],s)
        miss.extend(r for r,b in zip(rows,proofs) if not b)
    print('left',p,len(miss),Counter(map(len,miss)),dict(s))
    return base,extra,rep,seen,hidden,miss

if __name__=='__main__':
    for args in trials():quotient(*args)
