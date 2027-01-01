"""Exhaust small policies and counterexample pairs. Only elementary finite tests."""
from itertools import product
from historycover_gap_control import rows,ratio,winner
from historyshape_probe_control import faces


def images(v,ids):
    symbols=sorted(set(v))
    for xs in product(ids,repeat=len(symbols)):
        f=dict(zip(symbols,xs,strict=True))
        yield tuple(f[i] for i in v)


def run(where,build=False):
    patterns=[[0,1],[1,1,0],[0,1,2],[1,1,0,2],[0,1,1,1],
              [0,1,0,1,1],[1,2,0,1,2,2,2],[0,0,1,1]]
    trials=[list(map(tuple,faces(w))) for w in patterns]
    ws=sorted(set(v for ts in trials for v in ts))
    evidence=[]
    covers=[]
    for w,(_,h,g) in zip(ws,rows(where,list(map(list,ws))),strict=True):
        assert winner(h,w)!=winner(g,w)
        available=set()
        tested=set()
        for j,ts in enumerate(trials):
            for t in ts:
                for v in images(t,sorted(h)):
                    if ratio(v,w):
                        available.add(j)
                    if winner(h,v)!=winner(g,v):
                        tested.add(j)
        assert available==tested
        covers.append(available)
        evidence.append(tested)
    wins=fails=0
    for mask in range(1<<len(patterns)):
        qs={i for i in range(len(patterns)) if mask>>i&1}
        for j,ts in enumerate(trials):
            pred=all(covers[ws.index(t)]&qs for t in ts)
            checked=all(j not in seen or seen&qs for seen in evidence)
            assert pred==checked
            wins+=pred
            fails+=not pred
    # [0,1,2] covers [1,1,0] by merging, and [0,1] by filtering.
    assert 2 in covers[ws.index((1,1,0))] & covers[ws.index((0,1))]
    assert not any(ratio(v,[0,1]) for v in images([0,1,2],[0,1]))
    assert winner({0:{0:0}},[0,0])!=(winner({0:{}},[0,0]))
    print(len(ws),"witnesses",wins,"implications,",fails,"separations")
