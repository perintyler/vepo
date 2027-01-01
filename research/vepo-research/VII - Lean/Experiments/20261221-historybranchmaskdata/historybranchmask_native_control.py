"""Verify global isolation on the projected graph."""
from historybranchmask_isolate_control import verify
from historybranchraw_native_control import project


def run(where,build=False):
    order,gs=project()
    a,b=verify(3,order,gs)
    assert a and b==28
    print(a,"projected nonbottom isolations")
