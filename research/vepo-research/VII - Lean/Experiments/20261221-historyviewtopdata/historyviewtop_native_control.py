"""Compare reduced menus using projected lexical ranks."""
from historybranchraw_native_control import project
from historyviewtop_identified_control import compare,profiles


def run(where,build=False):
    order,graphs=project()
    reduced=[[e for e in g if e[0]!=order[4]] for g in graphs[:4]]
    menus=profiles(2,order[:4]+[5,6],reduced)
    for limited in [False,True]:
        compare(where,limited,menus)
    assert profiles(3,order,graphs)==profiles(3)
    print("Width-three reply partitions agree")
