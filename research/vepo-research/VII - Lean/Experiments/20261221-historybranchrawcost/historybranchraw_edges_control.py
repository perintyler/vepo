"""Separate constant answers from the active comparison and test forced root."""
from historybranchraw_charge_control import model,view,words,group


def run(where,build=False):
    count=forced=0
    samples=set()
    for n in range(4):
        gs=[model(n,t) for t in range(2**n)]
        for w in words(n,4):
            if 1 not in w and group(n,w):
                continue
            answers={view(g,w)[1] for g in gs}
            assert len(answers)==1
            if 1 in w:
                assert answers=={1 if len(w)>=2 else None}
                forced+=1
            samples.update(answers)
            count+=1
    assert {None,0,1,2}<=samples
    print(count,"constant cases including",forced,"with root")
