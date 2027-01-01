"""Recover all joint partitions from a disposable rank projection."""
from historybranchraw_native_control import project
from historyviewjointbasis_support_control import read,words,partition,covers


def run(where,build=False):
    order,graphs=project()
    values=[partition(graphs,w,0,order) for w in words(where,"poolFor",3)]
    assert values==read(where,"poolFor",3)
    raw=[partition(graphs,w,0,order) for w in words(where,"rawPool",3)]
    assert not covers(raw,values[11])
    print("Projected joint answers match the width-three obstruction")
