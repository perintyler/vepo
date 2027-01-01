"""Forgetting a past acquisition prevents a uniform policy."""
from historyobligations_graph_control import test,forced


def run(where,build=False):
    left=[(0,1,False,1),(1,0,False,3),(3,1,True,4)]
    right=[(0,0,False,2),(2,0,False,3)]
    cap=(1,0,(0,0))
    assert all(test(5,g,[0],cap) for g in [left,right])
    assert forced(5,left+right)[0]=={1}
    assert not test(5,left+right,[0],(2,0,(0,0)))
    assert test(6,left+right[:1]+[(2,0,False,5)],[0],cap)
    print("separate traces feasible, merged view blocked, splitting it restores feasibility")
