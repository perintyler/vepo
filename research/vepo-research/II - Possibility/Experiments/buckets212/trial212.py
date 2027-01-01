from factor212 import *
from guard188 import cases
from trial210 import inputs,price,residual
from ideal_index import Ideals
import json,sys

def assess(t,g,fees,sz,starts=None):
    gains=[a-b for a,b in fees.values()]
    w=Work()
    score,a,c,C,visits=face(g,gains,Work())
    print(t,'flow',score,a,c,C,visits,sz,flush=True)
    try:
        d,h,z=local(g,gains,w)
    except OverflowError as exc:
        print(t,'stop',repr(exc),w,flush=True)
        return
    assert z==(score,a,c,C,visits)
    print(t,'solve',d.entries,w,flush=True)
    if starts:
        routes=[route(d,h,g,x) for x in starts]
        print(t,'paths',routes)
    else:
        # For these penalties all states pass pins. Any proper ideal splitting a pair fails the goal.
        bad=[g.pred[b]|b for m in C for b in bits(m) if m&~(g.pred[b]|b)]
        assert not a|c and all(at(d,h,x)>0 for x in bad)
        print(t,'split',len(bad))
    w0=Work()
    try:e,q=transform(g,fees,w0)
    except OverflowError as exc:
        print(t,'refused reference',repr(exc),w0,flush=True)
    else:
        assert q[0]==sum(a for a,b in fees.values())-score
        n=equivalent(d,h,e,q)
        assert n==sz
        print(t,'checked',n,d.entries,e.entries,w["compare"],flush=True)
    if starts:return routes
if __name__=='__main__':
    for t,refs,g,cert,old,new,target in inputs(sys.argv[1:3]):
        S=len(g.ids)+1
        fees,add,free=price(g,old,new,target,S)
        starts=[0,g.universe,cert["mask"]]
        plans=assess(t,g,fees,cert["legal"],starts)
        orig=json.loads(next(r[4:] for r in (__import__('pathlib').Path(__file__).parent.parent/'history210'/'pass.log').read_text().splitlines()if r.startswith(t)))
        for i,(path,y)in enumerate(plans):
            assert replay(g,starts[i],path)==y
            assert path==orig['plans'][i][-1]
            assert list(residual(g,y,old,new,target))==orig['after'][i]
    for t,data in cases(sys.argv[3:]):
        g=Groups.compile(*data)
        S=len(g.ids)+1
        fees={b:(0,0)for b in g.pred}
        used=0
        for b,m in g.pred.items():
            if b&used or not m&~used:continue
            j=next(bits(m&~used))
            used|=b|j
            k=S*sum(g.units[i.bit_length()-1].bit_count()for i in (b,j))
            fees[b],fees[j]=(k,0),(0,k)
        assess('p'+t,g,fees,Ideals(g,Work()).size(g.universe))

