"""Test the extra joint component on rank projections."""
from historybranchraw_native_control import project
from historybranchbottom_law_control import verify
from historybranchbottom_raw_control import check


def run(where,build=False):
    order,gs=project()
    check(3,order,gs)
    print(verify(3,order,gs),"projected global comparisons")
