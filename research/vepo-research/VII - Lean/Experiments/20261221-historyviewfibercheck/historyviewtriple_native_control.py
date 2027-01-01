"""Replay the failure with joint targets ordered by projected IDs."""
from historybranchraw_native_control import project
from historyviewtriple_weak_control import strategies,weak


def run(where,build=False):
    order,graphs=project()
    small=[[e for e in g if e[0]!=order[4]] for g in graphs[:4]]
    weak(strategies(0,small,order[:4]+[5,6]))
