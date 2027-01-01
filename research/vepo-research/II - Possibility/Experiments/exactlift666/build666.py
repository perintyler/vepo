from relative665 import *
from dd665 import data665
from both666 import eliminate
from repair_rules import valid,labels,holds
from proof636 import model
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
        pending,R=hidden,sorted(base|extra)
        history=[]
        proof=Work()
        refine=Work()
        for level in (100,1000,5000,20000,1000000):
            pending,R,records=eliminate(pending,R,w,level)
            history+=records
            if not pending:break
            pure=set()
            mixed=defaultdict(list)
            for r in R:
                view=tuple(-t for t in r if abs(t) in seen)
                if len(view)==len(r):pure.add(r)
                else:mixed[view].append(r)
            tests=sorted(mixed)
            proof.charge('probes',len(tests),200000)
            doomed=refuted(sorted(base|pure),tests,proof)
            drop={r for q,b in zip(tests,doomed) if b for r in mixed[q]}
            print('prune',level,len(pending),len(R),len(pure),len(drop),dict(w),dict(proof))
            R=sorted(set(R)-drop)
            R=mixed_reduce(R,pending,seen,base,pure,refine)
            print('retained',level,len(R),sorted(pending)[:8],dict(refine))
        if pending:raise ValueError(len(pending))
        assert all(abs(t) in seen for r in R for t in r)
    except (OverflowError,ValueError) as exc:
        print('unknown',p,repr(exc),dict(w))
        return
    print('project',p,len(R),Counter(map(len,R)),dict(w))

    return U,F,M,seen,rep,history,R,w

def restore(V,x,D,doc,prefer,w):
    U,F,M,seen,rep,history,R,_=doc
    z=dict(x)
    for j,r in D.items():
        k=M[2*j][0]
        z[k]=all(holds(x,t) for t in r)
    assert set(z)==U and valid(z,F)
    y={i:z[i] for i in seen}
    assert valid(y,R)
    for i,pos,neg in reversed(history):
        y[i]=z[i] if prefer else False
        check=neg if y[i] else pos
        for row in check:
            w.charge("read",len(row))
            if not valid(y,[row]):
                y[i]=not y[i]
                break
    out={i:holds(y,rep[i]) for i in V}
    assert labels(out,D)==labels(x,D)
    return out

def facts():
    return dict(data665())|dict(data665('more'))
if __name__=='__main__':
    data=facts()
    for p,V,B,T,D in trials():
        C=data[p]
        doc=quotient(p,V,augmented(B,C),T,D)
        if doc:print("compiled",p,len(doc[5]),len(doc[6]),dict(doc[-1]))

