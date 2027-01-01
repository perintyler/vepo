from truth664 import *
from collections import defaultdict,deque
def implications(U,F,w):
    # Propagate all positive and negative units in parallel, even after a conflict.
    assumptions=sorted(U|{-i for i in U})
    rows=sorted(F)
    lanes=(len(assumptions)+63)//64
    allmask=(1<<len(assumptions))-1
    known=defaultdict(int,{t:1<<i for i,t in enumerate(assumptions)})
    index=dict(known)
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
    classes={}
    rep={TRUE:TRUE,-TRUE:-TRUE}
    for i in sorted(U):
        if bad&index[i]:j=-TRUE
        elif bad&index[-i]:j=TRUE
        else:
            pair=known[i]&~bad,known[-i]&~bad
            j=classes.setdefault(pair,i)
            classes[pair[::-1]]=-j
            assert index[j]&known[i] and index[i]&known[j]
        rep[i]=j
        rep[-i]=-j
    return rep
def simplify(rows,rep):
    out=set()
    for r in rows:
        z={rep[t] for t in r}-{-TRUE}
        if TRUE in z or any(-t in z for t in z):continue
        assert z
        out.add(tuple(sorted(z)))
    return out
def quotient(p,V,B,T,D):
    U,F,M=encode(V,B,D)
    w=Work()
    rep=implications(U,F,w)
    base=simplify(F,rep)
    extra=simplify(T,rep)-base
    seen={abs(rep[i]) for i in U-V}-{TRUE}
    hidden={abs(rep[i]) for i in U}-{TRUE}-seen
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
