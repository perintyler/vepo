"""A joint menu cannot isolate the bottom edge when any hit must be identified."""
from historyviewmenus_catalog_control import check


def run(where,build=False):
    rows=check(where,False,True)
    assert rows[12]==[2,3] and rows[8]==[1,2,3]
