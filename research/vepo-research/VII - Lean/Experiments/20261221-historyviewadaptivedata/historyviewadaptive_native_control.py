"""Repeat adaptive partition closure with projected lexical ranks."""
from historybranchraw_native_control import project
from historyviewadaptive_raw_control import compare,strategies


def run(where,build=False):
    order,graphs=project()
    small=[[e for e in g if e[0]!=order[4]] for g in graphs[:4]]
    for mode in [1,0]:
        compare(where,strategies(mode,small,order[:4]+[5,6]))
