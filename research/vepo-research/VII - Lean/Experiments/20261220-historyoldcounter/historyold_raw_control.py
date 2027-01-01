"""Evaluate both old winners with identity naming, no fresh rows."""
from ast import literal_eval
from historyold_controls import execute
from historyreplay_winner_control import check_old
from historyatomic_probe_control import separates
from range_order_control import answer


def check(where,t,w):
    src=f"#eval packet {w}"
    ids,g,h,v,center=literal_eval("".join(execute(where,src)))
    assert v==w and ids==list(dict.fromkeys(w))
    check_old((ids,g,h,center),w)
    assert all(not separates(g,h,ids,u) for u in t if len(set(u))>=2)
    assert answer(g,v)[1]==center and answer(h,v)[1]!=center
    print("old-only",v,"winners",answer(g,v),answer(h,v))


def run(where,build=False):
    check(where,[[0,1]],[0,1,2])
    check(where,[[0,1],[0,1,2]],[1,1,1,0])
