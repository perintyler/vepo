"""Check exact fresh counts and a broken competitor on the binary schedule."""
from historyprobe_input_control import programs,edges,view
from historycut_reach_control import chains


def run(where,build=False):
    _,(hi,lo)=chains(where)
    words=[[3,2],[3,2,3,2],[0,4,3,4,9],[1]*5]
    for w,(rs,q) in zip(words,programs(where,"binary",words),strict=True):
        extra=edges([0,1],hi,rs,q,2)
        assert len(rs)==len(set(w))+7
        assert sum(len(ps)==2 for _,ps in rs)==len(set(w))
        assert (view(hi+extra,q)!=view(lo+extra,q))==(len(set(w))>=2)
        restricted=[(x,ps[:1]) for x,ps in rs]
        one=edges([0,1],hi,restricted,q,1)
        assert view(hi+one,q)==view(lo+one,q)
    print("exact row and binary counts, singleton and four unary controls")
