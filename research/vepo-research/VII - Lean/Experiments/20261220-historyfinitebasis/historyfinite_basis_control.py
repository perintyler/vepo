"""An equivalent short panel may require words outside the target."""
from itertools import product
from historyatomic_face_control import matches
from historyfinite_ratio_control import tiny


def run(where,build=False):
    p=[[8,7]*k for k in range(2,6)]+[[99,7,7]*k for k in range(2,6)]
    assert all(tiny(w) not in p and len(tiny(w))<=3<len(w) for w in p)
    short=[v for n in range(2,4) for v in product(range(3),repeat=n) if len(set(v))>=2]
    panel=[v for v in short if any(matches(w,v) for w in p)]
    assert all(any(matches(v,w) for v in panel) for w in p)
    assert all(any(matches(w,v) for w in [p[4]]) for v in panel)
    assert all(matches(p[4],w) for w in p)
    assert not matches(p[0],p[4])
    print(len(panel),"mixed panel entries, one retained long generator suffices")
