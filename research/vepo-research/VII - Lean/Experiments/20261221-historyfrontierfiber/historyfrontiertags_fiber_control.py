"""Status changes can remove an obligation. A masked change can remain."""
from historyfrontiertags_tags_control import code


def run(where,build=False):
    groups=[{0},{1}]
    same=(None,"busy")
    changed=(None,"denied")
    h=code(groups,same,{0,1})
    assert code(groups,same,{0})==h
    assert code(groups,changed,{0})!=h
    assert code(groups,same,{1})!=h
    # When both coordinates are checked together, distinct failures can collide.
    groups=[{0,1}]
    assert code(groups,[None],{0})==code(groups,[None],{1})!=code(groups,[None],{0,1})
    print("masked failure, tag change and collision of two rejections")
