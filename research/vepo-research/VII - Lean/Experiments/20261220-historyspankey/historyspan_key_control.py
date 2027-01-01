"""Old winners are recovered at their exact summed distances."""
from historyspan_wire_control import cases,emit,edges,observe
from historyboth_entry_control import short,double
from range_order_control import answer
from walk_local_control import distances


def challenge(where,h,g,examples):
    cs=[]
    for w,v,f,b in examples:
        a=answer(h,[f[x] for x in v])
        assert a is not None
        d=[distances(h,x).get(a[1],0) for x in f]
        k=max(d[i] for i in v)
        cs.append((w,v,f,d,b,k))
    changes=0
    for (w,v,f,d,b,k),(a,t,q,r) in zip(cs,emit(where,cs),strict=True):
        arm=1 if w==v else 2
        ext=edges(a+t)
        _,c=answer(h,[f[x] for x in v])
        assert observe(h+ext,q)[arm][1]==c
        other=answer(g,[f[x] for x in v])
        predicted=other[1] if other and other[0]<=sum(d[x] for x in v) else b
        assert observe(g+ext,q)[arm][1]==predicted
        changes+=int(predicted!=c)
    return len(cs),changes


def run(where,build=False):
    cs=[(w,v,f,b) for w,v,f,_,b,k in cases() if k==1]
    n,a=challenge(where,short,double,cs)
    assert 0<a<n
    print(n,"ties won by old IDs,",a,"switches after doubling")
