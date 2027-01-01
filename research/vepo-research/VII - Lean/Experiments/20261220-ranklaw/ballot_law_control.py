"""Check the exact policy obstruction on bounded and empty graphs."""
from itertools import product
from pathlib import Path
import os
import tempfile


from ballot_strict_control import cloned, scores, best, examples


def choose(d,f):
    return min(d,key=lambda i:(d[i],f*(i>=3),i))


def run(where,build=True):
    sensitive=boundaries=0
    for h in examples():
        change=False
        for w in product((0,1),repeat=2):
            for s in range(7):
                p,qs=cloned(3,s,w)
                costs=scores(p,h,qs)
                c=choose(costs,1)
                flip=choose(costs,-1)!=c
                edge=c<3 and any(j>=3 and t==costs[c] for j,t in costs.items())
                assert flip==edge
                change|=flip
                boundaries+=int(edge)
        assert change==any(h)
        sensitive+=int(change)
    print(sensitive,"sensitive histories out of 16,",boundaries,"boundary changes")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="ballot-3-") as folder:
        run(Path(folder))
