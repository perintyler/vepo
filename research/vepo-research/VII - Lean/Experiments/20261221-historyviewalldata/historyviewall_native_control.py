"""Repeat the partition experiment with lexical ID order from a disposable fixture."""
from historybranchraw_native_control import project
from historyviewall_criterion_control import compare,product


def run(where,build=False):
    order,graphs=project()
    small=[[e for e in g if e[0]!=order[4]] for g in graphs[:4]]
    for rev,joint in product([False,True],repeat=2):
        compare(where,rev,joint,small,order[:4]+[5,6])
