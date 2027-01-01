from index665 import *
from fast665 import eliminate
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

def augmented(B,C):
    return B|{tuple(sorted(set().union(*map(set,c)))) for c in C}
def solve(p,V,B,T,D,C):
    doc=quotient(p,V,augmented(B,C),T,D)
    if doc is None:return
    base,extra,rep,seen,hidden,miss=doc
    w=Work()
    assert len(miss)<=10000
    keep=cover([tuple(-t for t in r) for r in miss],base,w)
    print('narrow',p,len(miss),len(keep),dict(w))
    return base,rep,seen,hidden,keep

if __name__=='__main__':
    positive=readresults()
    for args in trials():
        if args[0]!=(16,0):continue
        p=args[0]
        C=positive[p]
        try:chain(*args,C,solve(*args,C))
        except (OverflowError,AssertionError) as exc:print("exhausted",p,repr(exc))
