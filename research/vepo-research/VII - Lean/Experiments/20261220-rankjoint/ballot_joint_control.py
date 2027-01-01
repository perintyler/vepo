"""Compare strict and tied queries with refusal tags and a cold replay."""
from itertools import product
from pathlib import Path
import os
import tempfile


from ballot_law_control import cloned, scores, choose
from attached_trials_control import graphs


def bit(h,w,s,d):
    p,v=cloned(3,s,w)
    return choose(scores(p,h,v),d)==2


def run(where,build=True):
    states=[]
    for h,d in product(graphs(),(-1,1)):
        row=tuple(bit(h,[0,1]*2,2*m+5,d) for m in range(5))
        assert row==tuple(bit(h,[0,1]*2,2*m+5,-d) for m in range(5))
        assert bit(h,[0,1],2*h[0][1][1]+2,d)!=bit(h,[0,1],2*h[0][1][1]+2,-d)
        for tags in product(("yes","timeout"),repeat=5):
            key=(tags,frozenset(j for j,b in enumerate(row) if b and tags[j]=="yes"))
            obs=tuple(b if t=="yes" else t for b,t in zip(row,tags,strict=True))
            states.append((key,obs))
    assert all((x==y)==(a==b) for (x,a),(y,b) in product(states,repeat=2))
    cache=set()
    for i,hit in [(0,False),(None,False),(0,True),(64,False),(64,True)]:
        if i is None:
            assert not hit
            continue
        key,obs=states[i]
        assert not hit or key in cache
        cache={key}
        assert obs==tuple((j in key[1]) if t=="yes" else t for j,t in enumerate(key[0]))
    print(len(states)**2,"tag comparisons, cold replay passed, unscaled tie changes")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="ballot-4-") as folder:
        run(Path(folder))
