"""Distinct fresh labels can realize a merged old profile."""
from historycaps_lift_control import winner


def run(where,build=False):
    hs=[{3:{3:0,0:t,1:12,2:9},4:{4:0,0:t,1:5,2:14}} for t in [10,11]]
    for w in [[3,3,4],[3,4,4],[3,4]]:
        assert winner(hs[0],w)==winner(hs[1],w)
    for h in hs:
        for y,x in enumerate([3,3,4],5):
            h[y]={y:0}|{c:v+1 for c,v in h[x].items()}
    q=[5,5,6,7]
    assert [winner(h,[3,3,3,4]) for h in hs]==[(40,0),(41,1)]
    assert [winner(h,q) for h in hs]==[(44,0),(45,1)]
    print("caller multiplicities 2,1,1 distinguish using old multiplicities 3,1")
