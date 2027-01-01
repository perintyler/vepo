"""Graph replies on a fixed two-site family projected from a disposable CLI fixture."""
from historybranchraw_native_control import project
from historyviewfaith_global_control import globalcheck


def run(where,build=False):
    order,graphs=project()
    print(globalcheck(where,graphs,order),"projected menu decisions")
