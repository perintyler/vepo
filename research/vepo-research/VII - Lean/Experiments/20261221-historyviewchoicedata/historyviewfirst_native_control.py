"""Projected ordered keys for the selector."""
from historybranchraw_native_control import project
from historyviewfirst_early_control import compare
from historyviewfirst_selection_control import compare as check


def run(where,build=False):
    order,_=project()
    a,b=order[1],order[4]
    print(compare(where,a,b),"scans and",check(where,a,b),"individual projected decisions")
