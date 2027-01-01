from func664 import *
from audit662 import readresults
from collections import defaultdict,deque
def weaker(assumptions,F,w):
    # Propagate all positive and negative units in parallel, even after a conflict.

    rows=sorted(F)
    lanes=(len(assumptions)+63)//64
    allmask=(1<<len(assumptions))-1
    known=defaultdict(int)
    for i,q in enumerate(assumptions):
        for t in q:known[t]|=1<<i
    known[TRUE]=allmask
    pending=deque(range(len(rows)))
    queued=set(pending)
    watch=defaultdict(list)
    for i,r in enumerate(rows):
        for t in r:watch[-t].append(i)
    bad=0
    while pending:
        i=pending.popleft()
        queued.remove(i)
        r=rows[i]
        w.charge('lanes',len(r)*lanes)
        pref=[allmask]
        for t in r:pref.append(pref[-1]&known[-t])
        bad|=pref.pop()
        suf=allmask
        for t,left in zip(reversed(r),reversed(pref),strict=True):
            new=suf&left&~known[t]
            suf&=known[-t]
            if not new:continue
            known[t]|=new
            bad|=known[t]&known[-t]
            for j in watch[t]:
                if j not in queued:
                    queued.add(j)
                    pending.append(j)

    assert not bad
    full=(1<<len(assumptions))-1

    rows=[]
    for i,q in enumerate(assumptions):
        mask=full
        for t in q:mask&=known[t]
        assert mask>>i&1
        rows.append((mask.bit_count(),i,mask))
    return rows
def mixed_reduce(R,pending,seen,base,pure,work):
    out=set(pure)
    groups=defaultdict(list)
    Q=[]
    for r in R:
        if r in pure:continue
        part=tuple(t for t in r if abs(t) in pending)
        assert part
        groups[part].append((len(Q),r))
        Q.append(tuple(-t for t in r if abs(t) in seen))
    work.charge('bits',len(Q)*((len(Q)+63)//64),2000000)
    if not Q:return sorted(pure)
    rows=weaker(Q,base|pure,work)
    for part,items in groups.items():
        union=0
        for i,r in sorted(items,key=lambda z:(-rows[z[0]][0],z[0])):
            if union>>i&1:continue
            out.add(r)
            union|=rows[i][2]
        assert all(union>>i&1 for i,r in items)
    return sorted(out)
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
        pending,R=hidden,sorted(base|extra)
        proof=Work()
        refine=Work()
        for level in (100,1000,5000,20000,1000000):
            pending,R,_=eliminate(pending,R,w,level)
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
