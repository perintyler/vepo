from joint import studies
from branch import *
from atomic_total import certify
from atomic_orders import replay
from unittest.mock import patch
def study():
    tag,groups,f,_,_=next(row for row in studies() if row[0]=='021')
    a,b,up,down=groups.lift(f.a,f.b)
    g=Problem(a,b,len(groups.units),groups.pred)
    h=expand(g)
    assert h.a==up and h.b==down
    state=json.loads((Path(__file__).resolve().parent.parent/'consensus150'/'joint.json').read_bytes())['021']
    plan=state['result']['incumbent']
    T=plan['upper']
    print(T,sum(plan['misses']),cores(h),flush=True)
    w=Work()
    try:cost,seq=hybrid(g,h,T,w,sum(plan['misses']),Proof(None))
    finally:print(dict(w),flush=True)
    q,swaps=sort(g,seq or [1<<i for i in plan['order']])
    new=curve(g,q)
    ids=[j.bit_length()-1 for j in q]
    groups.realize(ids,f.a,f.b,new)
    print(cost,max(new),sum(new),swaps,ids,flush=True)
    x=0
    for j in q:
        x|=groups.units[j.bit_length()-1]
        if f.cost(x)==max(new):break
    assert f.concrete(x)==max(new)
    if max(new)==T:
        record=certify(groups,up,down,dict(plan,misses=new,order=ids))
        assert record is not None
        with patch('order_total.discover',side_effect=AssertionError):
            checked=replay(groups,up,down,json.loads(json.dumps(record)))
        print(checked)
if __name__=='__main__':study()
