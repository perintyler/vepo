"""Enumerate all candidates and compare with the certified probe list."""
from historyviewcapture_pair_control import data,passes,execute,queries,scripts


def run(where,build=False):
    rows=data(where)
    menus=scripts(queries(True))
    assert [all(passes(row,menus)) for row in rows]==[False]*7+[True]
    print("Every proper subset fails for the synthetic XOR reader")
