from proof import winners,get,plan
from order_total import solve
for tag,total,order in winners():
    f,_,L=get(tag)
    p=plan(tag)
    names=sorted(p['order'])
    try:
        obj=solve(names,f.a,f.b,p)
        assert obj['total']==total
        replay=solve(names,f.a,f.b,obj['plan'],obj['blocks'])
        assert replay['total']==total
        print(tag,total,obj['work'],replay['work'],flush=True)
    except (OverflowError,ValueError) as ex:print(tag,'failed',ex,flush=True)
