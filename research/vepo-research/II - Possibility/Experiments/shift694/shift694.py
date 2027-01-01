from stage693 import instance
from image_front import ImageFront,signed
from audit671 import whole,truth
from repair_rules import scope,toggle,holds,valid,labels
from preference_cores import simplify_units
from order_blocks import Work
from price_pruning import refuted
from attached_rules import TRUE
from collections import Counter,defaultdict
from random import Random
def find(p,doc):
    w=Work()
    x=p.witness(p.anchor)
    V=set(doc['coordinates'])
    S=set(doc['retained'])
    assert p.paid<=S and all(scope(p.obs[j])<=V for j in S)
    assert all(m<=V for c,d,m in p.records)
    forbidden={p.chunks[j][0] for j in S}
    post=p.final|signed(p.callers,p.active)
    f,res=simplify_units(sorted(post),w)
    f.add(TRUE)
    incident=defaultdict(list)
    for j,q in p.obs.items():
        for i in scope(q):incident[i].append(j)
    reasons=Counter()
    cands={}
    for i in sorted(x.keys()-V):
        w.charge('input',len(p.base))
        if not whole(x,{i},p.base):continue
        change={j for j in incident[i] if truth(x,{i},p.obs[j])}
        if not change or change&p.callers.keys():continue
        reasons['observed']+=1
        if any(p.chunks[j][0] in forbidden for j in change):continue
        reasons['disjoint']+=1
        t=i if x[i] else -i
        if t not in f:continue
        reasons['switch']+=1
        if not all(all(z in f for z in p.obs[j]) if j in p.active else any(-z in f for z in p.obs[j]) for j in change):continue
        reasons['terms']+=1
        cands[i]=change
    print('find',reasons,dict(w))
    print('candidates',[(i,sorted(j)) for i,j in cands.items()])
    return x,cands
def select(p,x,cands):
    w=Work()
    U=set()
    paid=set()
    for i,J in cands.items():
        w.charge("input",len(p.base)+2*len(p.obs))
        if J&paid or not whole(x,U|{i},p.base):continue
        if any(len(scope(r)&(U|{i}))>1 for r in p.obs.values()):continue
        U.add(i)
        paid.update(J)
    K={j:r for j,r in p.obs.items() if j not in paid}
    G=p.base|signed(K,p.active)
    fixed,_=simplify_units(sorted(G),w)
    for i in sorted(U):
        E=G|signed({j:p.obs[j] for j in cands[i]},p.active^cands[i])
        f,res=simplify_units(sorted(E),w)
        assert (-i if x[i] else i) in f
    print("selected",len(U),len(paid),len({p.chunks[j][0] for j in paid}),sorted(U),dict(w))
    return U
if __name__=='__main__':
    p,doc=instance()
    x,cands=find(p,doc)
    select(p,x,cands)
