"""Exercise target isolation on acquired ranks with synthetic shortcut choices."""
from historybranchlocal_fiber_control import verify
from historybranchraw_native_control import project


def run(where,build=False):
    order,gs=project()
    count=verify(3,order,gs)
    assert count
    print(count,"projected target classes")
