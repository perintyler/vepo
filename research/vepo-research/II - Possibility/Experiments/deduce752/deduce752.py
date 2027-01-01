from nearest_reduce import Propagation

def learn(rows,blocks,w):
    group={t:j for j,(_,g) in enumerate(blocks) for t in g}
    for step in range(4):
        state=simplify_units(rows,w)
        assert state
        fixed,tail=state
        p=Propagation(tail,w)
        learned=set()
        used=Counter(group[t] for t in fixed if t in group)
        for i in sorted(set(map(abs,p.incident))):
            for v in [i,-i]:
                u=p.propagate([v])
                if u is None:
                    learned.add(-v)
                    continue
                w.charge("reachcost",len(u)+len(blocks))
                extra=Counter(group[t] for t in u if t in group)
                if sum(max(0,extra[j]+used[j]-b) for j,(b,g) in enumerate(blocks))>1:
                    learned.add(-v)
        assert not any(-v in learned for v in learned)
        w["force"+str(step)]=len(learned)
        if not learned:break
        rows.update(frozenset([v]) for v in learned)
from credit749 import *
from series739 import Series

class Uncut(Series):
    peel=Peel.peel
    prepare=Peel.prepare

def solve(args,w,mode='B',yes=set(),no=set()):
    ix=Nearest(*args)
    if not ix.count:return 0,0
    physical,rows,flags,payments,top=encode(*args[:4],ix.obs,w)
    fixed,tail=simplify_units(physical,w)
    outside=payments-set(map(abs,fixed))
    blocks=[]
    if mode!='A':
        active=reachable(frozenset(map(frozenset,tail)),w)
        minimum=optimizer(payments,w)
        total=len(payments&fixed)
        for part in components(active,w):
            local={abs(t) for c in part for t in c}&payments
            assert local<=outside
            outside-=local
            b=minimum(part)
            total+=b
            blocks.append((b,local))
        assert total==ix.distance
        cap=1
    else:cap=ix.distance+1-len(fixed&payments)
    w['slack']=len(outside)

    blocks.append((0,outside))
    extra=Budget()
    try:learn(rows,blocks,extra)
    finally:
        for k,n in extra.items():w["learn_"+k]=n
    simple,visible,fixed,expand=reduce_formula(rows,flags,w)
    seq=graded_order(simple,visible,expand,w)
    excess=mode in 'CD'
    if not excess:outside=payments
    obj=SimpleNamespace(bad=False,base=len(outside&fixed),rows=simple,visible=visible,
        cost=Counter(expand[i] for i in outside if i in expand),
        channels={i-TRUE-1:t for i,t in expand.items() if i>TRUE},
        on={i-TRUE-1 for i in fixed if i>TRUE})
    precision(1)
    z=(Limited if mode=="D" else Uncut)(seq)
    try:
        buckets=z.prepare(obj,seq,yes,no)
        w["before"]=z.w["nodes"]
        t=z.finish(buckets)
        if t and not excess:t=(t[0]-ix.distance,)+t[1:]
        if t is None or t[0]>1:out=(0,0)
        elif t[0]==1:out=(0,t[1])
        else:out=t[1:]
        if not yes and not no:assert out[0]==ix.count
        return out
    finally:
        if hasattr(z,"last"):w["at"]=z.last[0]
        for k,v in z.w.items():w["dd_"+k]=v

def trial(key,args):
    w=Budget()
    gc.collect()
    memory()
    try:
        t=solve(args,w)
        print("ok",key,t,w["before"],w["dd_nodes"],dict(w))
        if key==((8,0),0):assert t==(35,613063)
        if key==((8,0),8):assert t==(35,647538)
        if key=='double':assert t==(211344603217920000,8102881639173980160000)
    except (OverflowError,RecursionError) as e:print("unknown",key,str(e),dict(w))
if __name__=='__main__':
    for key,args in cases():
        if key in ['double',((16,0),5)] or (key[0]==(8,0) and key[1] in (0,1,2,3,8)):trial(key,args)
