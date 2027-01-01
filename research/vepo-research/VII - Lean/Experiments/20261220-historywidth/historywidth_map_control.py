"""Map a first-occurrence face onto a short representative."""
from itertools import product
from historyatomic_face_control import matches,faces,images,ratio
from historyfinite_ratio_control import tiny


def run(where,build=False):
    checked=0
    for w in product([4,90,1],repeat=5):
        if len(set(w))<2:
            continue
        v=tiny(w)
        for u in [[3,5,5,13,3,77,8],[0,0,1,2,3],[9,10,11]]:
            if len(set(u))<len(v):
                continue
            r=list(dict.fromkeys(u))[:len(v)]
            assert r in faces(u) and ratio(v,w)
            assert matches(u,w)
            checked+=1
    u=[1,2,3]
    assert not any(ratio(v,[0,1]) for v in images(u,[0,1]))
    assert matches(u,[0,1])
    print(checked,"assignments, first-occurrence filtering matters")
