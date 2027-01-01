"""Long lists can fail a short support test."""
from historyatomic_face_control import matches


def run(where,build=False):
    tests=0
    for d in range(2,5):
        w=list(range(d))
        narrow=[[j]*8+[j+1]*8 for j in range(7)] if d>2 else [[3]*17]
        assert all(not matches(u,w) for u in narrow)
        for k in range(1,6):
            for u in [list(range(k)),[0]*7+list(range(k))]:
                assert matches(u,w)==(k>=d)
                tests+=1
    assert not matches([0]*4+[1]*4,[0,1,1])
    print(tests,"width comparisons, balanced long word cannot realize unbalanced subword")
