"""Use ranks of fresh IDs as keys with no claim about Vepo policies."""
from historybranchraw_native_control import project
from historyviewinterval_test_control import check
from historyviewinterval_interval_control import intervals


def run(where,build=False):
    order,_=project()
    a,b=order[1],order[3]
    print(check(where,a,b),"ranked scans and",intervals(where,a,b),"ranked intervals")
