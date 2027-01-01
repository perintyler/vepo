from git_line_order import lines,matches,load
from anchors import optimum,gaps,decode
from collections import Counter
from itertools import islice

def earliest(a,b):
    # independent table for maximum length and lex-first anchor word.
    row=[()]*(len(b)+1)
    for x in reversed(a):
        new=[()]*(len(b)+1)
        for j in reversed(range(len(b))):
            new[j]=(x,)+row[j+1] if x==b[j] else min([new[j+1],row[j]],key=lambda w:(-len(w),w))
        row=new
    i=j=0
    chain=[]
    for token in row[0]:
        i=a.index(token,i)
        j=b.index(token,j)
        chain.append((i,j))
        i+=1
        j+=1
    return chain

from frame import frame_binary
from branch_map import branch_map
from itertools import product
def spell(plan,bits):
    it=iter(bits)
    return sum((g[next(it)] if len(g)>1 else g[0] for g in plan),())
ids,_,regular,_,source=load()
print(ids[-1],source)
C=Counter()
control_stats=Counter()
stats={i:Counter() for i in (1,3,999)}
for path,versions in sorted(regular.items()):
    for (_,s),(_,t) in zip(versions,versions[1:]):
        if not s or not t or s==t or max(len(s),len(t))>10000:
            continue
        if C['cases']>=100 or C['bytes']+len(s)+len(t)>2000000:
            continue
        C['bytes']+=len(s)+len(t)
        a,b=tuple(lines(s)),tuple(lines(t))
        if max(len(a),len(b))>160 or C['cells']+len(a)*len(b)>400000:
            continue
        C['cells']+=len(a)*len(b)
        groups=[tuple(dict.fromkeys(w+marker for w in pair)) for pair,marker in gaps(a,b,earliest(a,b))]
        from basis import learn_once
        from once import _emit
        from linked import linked_difference
        from itertools import combinations
        from random import Random
        p=[]
        names=[]
        for g in groups:
            if len(g)==1:p.append(g)
            else:
                p.append((len(names),*g))
                names.append(len(names))
        Random(822+C['cases']).shuffle(names)
        from recover import recover_once,sample_bound
        from probe import audit_once
        from ribbon import encode
        k=len(names)
        N=1<<k
        def noisy(on):
            if k>=4 and all(i in on for i in range(4)):return (b'!damaged!',)
            return _emit(p,on)
        def assignment(m):return {n for i,n in enumerate(names) if m>>i&1}
        history={}
        def call(on):
            w=noisy(on)
            m=sum(1<<i for i,n in enumerate(names) if n in on)
            history[m]=w
            C['training_bytes']+=sum(map(len,w))
            return w
        rng=Random(841+C['cases'])
        samples=range(N) if N<=16 else [rng.randrange(N) for _ in range(16)]
        C['cases']+=1
        try:q=recover_once(names,call,samples,work=C)
        except ValueError:
            C['failed']+=1
            continue
        ok=linked_difference(p,q) is None
        C['correct']+=ok
        packed=encode([tuple([b''.join(g[0])]) if len(g)==1 else (g[0],b''.join(g[1]),b''.join(g[2])) for g in q])
        C['proposal_bytes']+=len(packed)
        for control in (False,True):
            plan=tuple(q)
            # material change to baseline, included for negative control
            if control:plan=(((b'!control!',),),)+tuple(q)
            def equals(m):
                on=assignment(m)
                return noisy(on)==_emit(plan,on)
            known={m:_emit(plan,assignment(m))==v for m,v in history.items()}
            verdict=audit_once(k,N//16,equals,Random(842000+2*C['cases']+control).randrange,known=known)
            target=control_stats if control else C
            target.update(probes=verdict.probes,accepted=verdict.accept==True,exact=verdict.exact,
                          undecided=verdict.accept==None,mask_bits=verdict.probes*k,
                          wrong=verdict.accept!=None and verdict.accept!=(ok and not control))
print(C)
print(control_stats)
