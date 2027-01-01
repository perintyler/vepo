"""Compare both compilers on keys ranked by a disposable Vepo fixture."""
from historybranchraw_native_control import project
from historyviewloops_graph_control import allchecks


def run(where,build=False):
    order,_=project()
    print(allchecks(where,order[2],order[4]),"ranked incremental decisions")
