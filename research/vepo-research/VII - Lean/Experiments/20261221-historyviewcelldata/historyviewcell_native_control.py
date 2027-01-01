"""Reuse bounded graph replies as questions in the adaptive class test."""
from historybranchraw_native_control import project
from historyviewcell_class_control import check
from historyviewfiber_two_control import ranks,view


def run(where,build=False):
    order,graphs=project()
    graphs=[[e for e in g if e[0]!=order[4]] for g in graphs[:4]]
    order=order[:4]+[5,6]
    replies=[[view(g,[order[i] for i in w]) for g in graphs]
             for w in [[2,5],[3,5],[2,3,5],[2,3,5,5]]]
    for mode in range(3):
        assert check([ranks(row if mode==0 else [a[mode] for a in row]) for row in replies])==0
