"""Reverse transfer needs collision witnesses only with multiple hits."""
from historyviewmenus_catalog_control import check,table


def run(where,build=False):
    for joint in [False,True]:
        rows=check(where,True,joint)
        forward=table(where,False,joint)
        for m,xs in enumerate(rows):
            if m.bit_count()==1:
                assert xs==[m.bit_length()-1]
            else:
                assert xs==forward[m]
