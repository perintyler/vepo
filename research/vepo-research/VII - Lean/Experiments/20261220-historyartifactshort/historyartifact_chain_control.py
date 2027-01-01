"""Check reach loss and the preserved-reach binary failure on emitted data."""
from historyartifact_mark_control import packets
from historycut_score_control import probe,answer
from historyboth_entry_control import view


def run(where,build=False):
    pair=[[0,1]]
    cases=[(0,0,[],[[0,1,2,3]]),(4,0,[[]],[[0,1,2,3]]),(1,2,pair,pair),(0,4,pair,pair)]
    for i,(ids,h,g) in enumerate(packets(where,cases)):
        assert ids==[0,1] and answer(h,ids)==(3,1)
        if i<2:
            assert answer(g,ids) is None
            assert view(h,[0,1,6,7])[0]!=view(g,[0,1,6,7])[0]
        else:
            assert answer(g,ids)==(4,1) and view(h,ids)==view(g,ids)
            e=probe(*ids)
            assert view(h+e,[9,10])!=view(g+e,[9,10])
    print("two padded reach witnesses and two binary score witnesses")
