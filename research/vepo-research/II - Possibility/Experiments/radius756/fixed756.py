from nearest_reduce import Propagation

def learn(rows,blocks,w,k):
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
                if sum(max(0,extra[j]+used[j]-b) for j,(b,g) in enumerate(blocks))>k:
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

def solve(args,w,k,mode='B',yes=set(),no=set()):
    ix=Nearest(*args)
    if not ix.count:return (0,)*(k+1)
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
    try:learn(rows,blocks,extra,k)
    finally:
        for metric,n in extra.items():w["learn_"+metric]=n
    simple,visible,fixed,expand=reduce_formula(rows,flags,w)
    seq=graded_order(simple,visible,expand,w)
    excess=mode in 'CD'
    if not excess:outside=payments
    obj=SimpleNamespace(bad=False,base=len(outside&fixed),rows=simple,visible=visible,
        cost=Counter(expand[i] for i in outside if i in expand),
        channels={i-TRUE-1:t for i,t in expand.items() if i>TRUE},
        on={i-TRUE-1 for i in fixed if i>TRUE})
    precision(k)
    z=(Limited if mode=="D" else Uncut)(seq)
    try:
        buckets=z.prepare(obj,seq,yes,no)
        w["before"]=z.w["nodes"]
        t=z.finish(buckets)
        if t and not excess:t=(t[0]-ix.distance,)+t[1:]
        assert t is None or t[0]>=0
        out=(0,)*(k+1) if t is None or t[0]>k else (0,)*t[0]+t[1:k+2-t[0]]
        if not yes and not no:assert out[0]==ix.count
        return out
    finally:
        if hasattr(z,"last"):w["at"]=z.last[0]
        for k,v in z.w.items():w["dd_"+k]=v


def trial(key,args):
    root=Path(__file__).parent.parent
    prior=(root/"dual753/uniform.log").read_text()
    first=None
    for k in (2,4):
        if k==4 and key not in ['double','greedy',((8,0),0),((8,0),8),((16,0),5),((80,64),5)]:continue
        gc.collect()
        memory()
        w=Budget()
        try:
            t=solve(args,w,k)
            print("ok",key,k,t,sum(w["learn_force"+str(i)] for i in range(4)),w['before'],w['dd_nodes'],dict(w))
            assert 'ok '+str(key)+' '+str(t[:2])+' ' in prior
            for s in (root/'slack739/scope.log').read_text().splitlines():
                prefix='ok '+str(key)+' '+str(k)+' '
                if s.startswith(prefix):assert ast.literal_eval(s[len(prefix):].split(")")[0]+")")[1:]==t
            if k==2:first=t
            if first:assert t[:3]==first
        except (OverflowError,RecursionError) as e:print("unknown",key,k,str(e),dict(w))
if __name__=='__main__':
    for key,args in cases():trial(key,args)
