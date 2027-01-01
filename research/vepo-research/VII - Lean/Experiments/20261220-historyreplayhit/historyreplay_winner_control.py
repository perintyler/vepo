"""Recompute the old score and winner directly from the emitted edges."""
from historyreplay_origin_control import get
from range_order_control import answer
from walk_local_control import distances


def check_old(row,v):
    ids,g,h,*_,center=row
    assert set(h)<set(g) and len(set(g)-set(h))==1
    assert all(set(distances(e,x))&set(ids)=={x} for e in (g,h) for x in ids)
    assert answer(g,v)==(len(v)*(len(v)+1),center)
    assert answer(h,v)[1]!=center and center not in distances(h,v[0])


def run(where,build=False):
    for w in [[3,4],[3,3,4],[3,4,5],[3,4,5,6]]:
        check_old(*get(where,2,[],[w]))
    print("four old winner changes at the computed tie score")
