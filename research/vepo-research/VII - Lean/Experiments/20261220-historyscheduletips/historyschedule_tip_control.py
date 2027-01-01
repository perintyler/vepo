"""Omitted first occurrences are roots, never one root per omitted position."""
from historyschedule_order_control import valid,get


def run(where,build=False):
    row,v=get(where,2,[[0,0,0,1]],[[9,0,1,2]])
    ids,_,_,rs,w,u,q,r=row[:8]
    assert len(v)==3 and len(u)==3 and len(w)==4
    dropped=set(q)-set(r)
    assert len(dropped)==1 and rs[0]==(next(iter(dropped)),[])
    assert dropped<=set(dict(rs)[r[0]])
    assert valid(ids,rs) and not valid(ids,rs[1:]+rs[:1])
    assert not valid(ids,sorted(rs))
    repeat,_=get(where,2,[[0,0,0,1]],[[9,0,9,2]])
    assert repeat[4]!=repeat[5] and set(repeat[6])==set(repeat[7])
    print("discarded root required before selected tip, numeric sorting failed")
