"""A first-occurrence image can be unbalanced when labels merge."""
from historyinterface_cap_control import project
from historykcost_profile_control import realize
from historyatomic_face_control import matches


def run(where,build=False):
    d=[0,1,2,3]
    raw=project([d],2,raw=True)
    full=project([d],2)
    assert full-raw=={(1,2)} and all(not matches(realize(p),[0,0,1]) for p in raw)
    assert matches([0,0,1,2,3],[0,0,1])
    assert matches([0,0,1,2],[0,0,1])
    assert not matches([0,1,2],[0,0,0,1])
    print("raw-only misses 2:1, projected first occurrences can be nonuniform")
