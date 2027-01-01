"""Literal disjointness is insufficient and policy-wide separation unnecessary."""
from historyadd_union_control import apart,maxima,pool
from historyatomic_face_control import matches
from historykcost_profile_control import realize


def run(where,build=False):
    x={(1,2),(1,1)}
    y={(1,3),(1,1)}
    assert not apart(x,y) and apart(maxima(x),maxima(y))
    assert len(maxima(x|y))==2
    assert len(maxima({(1,1),(1,2)}))==1
    n=0
    for u in pool:
        for v in pool:
            a,b=realize(u),realize(v)
            c=[11-i for i in a[::-1]]*2
            d=[42+i for i in b[::-1]]*3
            assert matches(a,b)==matches(c,d)
            n+=1
    print(n,"scaled and renamed basis pairs, two separation shortcuts refuted")
