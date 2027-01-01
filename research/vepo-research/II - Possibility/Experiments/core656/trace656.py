from verify655 import *
import verify655 as source
from repair_rules import valid
from proof636 import model
import json

def pin(program):
    return set(i for ix in program for choices in ix.table.values() for M,L,T in choices for i in M)

def slice_rows(program,F,G,D,K,w):
    touches=pin(program)
    needed=set(touches)
    for ix in program:
        for r in ix.guards:needed.update(scope(r))
        for entries in ix.table.values():
            for S,L,T in entries:
                for p,r,n in T:needed.update(scope(r))
    for r in list(D.values())+[r for p,r,n in K]:
        if scope(r)&touches:needed.update(scope(r))
    mandatory={r for r in F if scope(r)&touches}
    keep=set(mandatory)
    pool=set(F)
    def trace(rows,signs,conflict):
        known={TRUE:()}
        for t in signs:
            if -t in known:return
            known[t]=()
        pending=rows
        while True:
            out=[]
            changed=False
            for r in pending:
                w.charge('trace',len(r))
                if not known.keys().isdisjoint(r):continue
                missing=[t for t in r if -t not in known]
                if not missing:
                    roots=[tuple(r)]
                    break
                if len(missing)==1:
                    known[missing[0]]=tuple(r)
                    changed=True
                else:out.append(r)
            else:
                if changed:
                    pending=out
                    continue
                assert not conflict
                roots=[known[t] for t in known if abs(t) in needed]
            break
        seen=set()
        while roots:
            r=roots.pop()
            if r in seen:continue
            seen.add(r)
            if r in pool:keep.add(r)
            if r and all(abs(t)>TRUE for t in r):
                s=tuple(t-TRUE if t>0 else t+TRUE for t in r)
                if s in pool:keep.add(s)
            roots.extend(known[-t] for t in r if -t in known)
    def root(rows,signs,work):
        result=propagate(rows,signs,work)
        trace(rows,signs,result is None)
        return result
    def batch(rows,tests,work):
        answer=refuted(rows,tests,work)
        for r,b in zip(tests,answer):
            if b:trace(rows,r,True)
        return answer
    source.propagate,source.refuted=root,batch
    try:assert verify(program,F,G,D,K,w)
    finally:source.propagate,source.refuted=propagate,refuted
    return mandatory,keep

def trial(plan,A,G,D,K,w):
    w.charge('attempts',1,1000)
    try:return verify(plan,sorted(A),G,D,K,w)
    except Decline:return False
def trim(plan,mandatory,keep,G,D,K,w):
    assert trial(plan,keep,G,D,K,w)
    R=keep.copy()
    order=sorted(R-mandatory,key=lambda r:(-len(r),r))
    for r in order:
        if trial(plan,R-{r},G,D,K,w):R.remove(r)
    assert trial(plan,R,G,D,K,w)
    return R
def rows():
    for p,V,F,G,D,raw in data():
        if p[0]!=16:continue
        K=chunks(raw)
        E=Frontier(F,G,D,K)
        plan=rename(E,lambda i:i)
        before=len(F)
        flat=sorted(set(F))
        w=Work()
        mandatory,keep=slice_rows(plan,flat,G,D,K,w)
        z=Work()
        first=trial(plan,mandatory,G,D,K,z)
        proved=trial(plan,keep,G,D,K,z)
        print('trace',p,before,len(flat),len(mandatory),len(keep),first,proved,dict(w))
        if not proved:continue
        R=trim(plan,mandatory,keep,G,D,K,z)
        print('final',p,len(R),len(set().union(*(scope(r) for r in R))),dict(z))
        print('core',json.dumps([p,sorted(R)]))
        yield p,V,flat,G,D,K,plan,R
if __name__=='__main__':
    list(rows())
