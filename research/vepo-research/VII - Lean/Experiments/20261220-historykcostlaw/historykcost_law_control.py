"""Check boundary prices, order changes and equal-count target transfers."""
from historykcost_profile_control import required
from historyinterface_cap_control import project
from historyatomic_face_control import matches
from historykcost_controls import execute


def run(where,build=False):
    lines=execute(where,"""#check cost
#check distinctDecision
#check uniformDecision
example : Reps 1 7 [] := zero (by decide)
example : Reps 7 1 [] := zero (by decide)
example : Reps 7 5 [List.range 5] := single (by decide) (by decide)
""")
    assert any("distinctDecision" in s for s in lines)
    prices=[len(required(k,7)) for k in range(9)]
    assert prices==[0,0,8,9,6,3,1,1,1]
    for w in [[4,8,1],[8,4,1,1,8,4]]:
        assert matches([0,1,2],w) and matches(w,[0,1,2])
        for k in range(4):
            assert project([w],k)==project([[0,1,2]],k)
    assert not matches([0,1,2],[4,4,8,1])
    print("d=7 costs by cap",prices,"and uniform transfers passed")
