"""Vary event keys using disposable rank projections."""
from historybranchraw_native_control import project
from historyviewindex_factor_control import compare


def run(where,build=False):
    order,_=project()
    print(compare(where,order[0],order[1]),"ordered-key policy decisions")
