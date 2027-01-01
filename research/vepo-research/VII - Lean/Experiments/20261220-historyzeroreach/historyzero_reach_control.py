"""Padding an arbitrary word extracts both directions on the old pair."""
from ast import literal_eval
from historyzero_controls import execute
from historyboth_entry_control import view
from range_order_control import distances


def run(where,build=False):
    w=[4,8,2,8,3,4]
    q=literal_eval("".join(execute(where,f"#eval List.map (name 10 8 3 0 1) {w}")))
    assert q==[14,0,12,0,1,14]
    for g in [[],[(0,1)],[(1,0)],[(0,1),(1,0)]]:
        t,a,b=view(g,q)
        assert (1 in t)==(1 not in distances(g,0))
        assert (0 in t)==(0 not in distances(g,1))
        assert a is None and b is None
        print("edges",g,"maxima",t)
