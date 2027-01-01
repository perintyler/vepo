"""Project lexical Vepo ranks for the menu-pair validation checks."""
from historybranchraw_native_control import project
from historyviewpairs_sample_control import runpair


def run(where,build=False):
    order,graphs=project()
    small=[[e for e in g if e[0]!=order[4]] for g in graphs[:4]]
    for joint in [False,True]:
        runpair(where,joint,small,order[:4]+[5,6])
