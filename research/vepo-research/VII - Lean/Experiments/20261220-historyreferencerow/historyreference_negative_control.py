"""Merging an obstructed pair hides a changed graph."""
from historyreference_choice_control import certs
from historyunknown_raw_control import emit
from range_order_control import answer


def run(where,build=False):
    ids=list(range(4))
    a=[(0,1),(1,2),(2,3),(1,3)]
    d=a+[(0,2)]
    plan,=certs(where,ids,[a])
    assert plan==[((0,2),3),((0,3),3),((1,3),3)]
    keys=[(x,y,k) for (x,y),k in plan]+[(0,3,4)]
    probes=list(zip(keys,emit(where,keys),strict=True))
    def bits(g):
        return [answer(g+chain,[x,100])[1]==y for (x,y,_),chain in probes]
    assert bits(a)==[False,False,True,True]
    assert bits(d)==[True,False,True,True]
    print("direct and pooled replies",bits(a),bits(d))
