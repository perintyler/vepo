from credit749 import *
from series739 import Series

class Uncut(Series):
    peel=Peel.peel
    prepare=Peel.prepare

def solve(args,w,mode,yes=set(),no=set()):
    ix=Nearest(*args)
    if not ix.count:return 0,0
    physical,rows,flags,payments,top=encode(*args[:4],ix.obs,w)
    fixed,tail=simplify_units(physical,w)
    outside=payments-set(map(abs,fixed))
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
            top,flag=mark(local,b+1,top,rows,w)
            if flag:outside.add(flag)
        assert total==ix.distance
        cap=1
    else:cap=ix.distance+1-len(fixed&payments)
    w['slack']=len(outside)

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
        print("stage",mode,z.phase,z.last)
        for k,v in z.w.items():w["dd_"+k]=v

def trial(key,args):
    values=set()
    prior=Path(__file__).parent.parent/'credit749/scope.log'
    for s in prior.read_text().splitlines():
        prefix="ok "+str(key)+" True "
        if s.startswith(prefix):values.add(ast.literal_eval(s[len(prefix):].split(' {')[0]))
    for mode in ('ABCD' if key==((8,0),8) else 'ABC'):
        gc.collect()
        memory()
        w=Budget()
        try:
            t=solve(args,w,mode)
            values.add(t)
            print("ok",key,mode,t,w["before"],w["dd_nodes"],dict(w))
            assert len(values)==1
        except (OverflowError,RecursionError) as e:print('unknown',key,mode,str(e),dict(w))
if __name__=='__main__':
    for key,args in cases():
        if key in ['double',((8,0),0),((8,0),8),((16,0),5)]:trial(key,args)
