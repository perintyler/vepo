"""Smaller budgets can suffice, singleton fit alone can also fail."""
from historyviewbundle_fixed_control import decisions,subsets


def run(where,build=False):
    limits=[[5,6,3,3,3],[2,4,2,2,2],[2,1,1,1,1],[2,3,1,2,2]]
    rows=decisions(where,[[0,1,2]],limits,subsets(3),True)
    src,dst,small,mixed=(rows[i:i+8] for i in range(0,32,8))
    assert src==dst and not src[7]
    assert all(small[i] for i in (1,2,4)) and not small[3] and src[3]
    assert mixed[3] and not mixed[6]
    print("Full transfer on smaller budgets and two failures despite singleton fit")
