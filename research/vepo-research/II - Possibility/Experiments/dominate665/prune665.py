from func664 import *
from audit662 import readresults
from collections import defaultdict,deque
def cover(assumptions,F,w):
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
    union=0
    keep=[]
    rows=[]
    for i,q in enumerate(assumptions):
        mask=full
        for t in q:mask&=known[t]
        assert mask>>i&1
        rows.append((mask.bit_count(),i,mask))
    for size,i,mask in sorted(rows,key=lambda z:(-z[0],z[1])):
        if union>>i&1:continue
        keep.append(assumptions[i])
        union|=mask
    assert union==full
    return keep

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
    for args in trials():solve(*args,positive[args[0]])
