"""Use fixture key order on the one-bit instance."""
from historybranchraw_native_control import project
from historyviewjoint_factor_control import check


def run(where,build=False):
    order,_=project()
    print(check(where,order[2],order[1]),"ranked joint decisions")
