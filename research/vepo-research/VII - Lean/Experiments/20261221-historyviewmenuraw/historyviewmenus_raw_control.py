"""Raw-only tests can isolate the edge from zero to mask one."""
from historyviewmenus_catalog_control import check


def run(where,build=False):
    rows=check(where,False,False)
    assert rows[12]==[0,1,2,3] and rows[6]==[1,2]
