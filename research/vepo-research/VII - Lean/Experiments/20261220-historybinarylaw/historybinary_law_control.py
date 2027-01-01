"""A finite decision can require more tests at a smaller interface cap."""
from historyinterface_cap_control import project
from historyatomic_face_control import matches


def run(where,build=False):
    w=[0,1,2,3]
    a,b=[0,0,1],[0,0,0,1]
    assert project([w],2)==project([a,b],2)
    assert not matches(a,b) and not matches(b,a)
    assert project([w],2)>project([a],2) and project([w],2)>project([b],2)
    assert project([w],4)>project([a,b],4)
    assert matches(w,a) and matches(w,b)
    print("one unrestricted target gives two essential projected tests at cap two")
