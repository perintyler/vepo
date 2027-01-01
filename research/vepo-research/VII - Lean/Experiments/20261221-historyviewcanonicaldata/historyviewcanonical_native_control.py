"""Recover minimal split counts from graph projections."""
from historybranchraw_native_control import project
from historyviewcanonical_force_control import words,minimal,partition,covers


def run(where,build=False):
    order,graphs=project()
    for mode,expr in [(1,"rawList"),(2,"redList")]:
        keys=[partition(graphs,w,mode,order) for w in words(where,expr,3)]
        assert keys==minimal(where,3,mode)
        assert all(not covers(set(keys)-{p},p) for p in keys)
        print(mode,len(keys),"irredundant projected splits")
