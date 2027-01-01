"""Check repeated and oversized padded queries on the no-detour pair."""
from historyprobe_input_control import programs,edges,view
from historycut_reach_control import chains


def run(where,build=False):
    (hi,lo),_=chains(where)
    words=[[0,1],[6,4,4],[9,2,5,6,9],[2,7,8,7,0,1,2]]
    for w,(rs,q) in zip(words,programs(where,"padded",words),strict=True):
        assert len(rs)==len(set(w))
        assert edges([0,1],hi,rs,q,0)==[]
        assert set(q)&{0,1}=={0,1}
        assert 1 not in view(hi,q)[0] and 1 in view(lo,q)[0]
        if len(set(w))>2:
            assert set(q)-{0,1} and view(hi,q)[1:]==view(lo,q)[1:]
    print("four padded assignments, oversized cases detected by maximal lists")
