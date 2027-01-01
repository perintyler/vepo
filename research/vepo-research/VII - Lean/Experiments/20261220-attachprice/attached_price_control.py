"""Test threshold answers and the one-edge-short counterexample."""
from itertools import product
from pathlib import Path
import os
import tempfile


from attached_trace_control import layout, routes, examples


def best(r,w):
    d=[{c:min(j for z,j in r[x] if z==c) for c,_ in r[x]} for x in w]
    return min(((sum(row[c] for row in d),c) for c in set.intersection(*(set(row) for row in d))),default=None)


def word(t,s,w):
    return [t+s+1]+[t+s+2+x for x in w[1:]]


def words():
    return [w for n in range(2,6) for w in product(range(2),repeat=n)]


def run(where,build=True):
    total=ties=absent=0
    for h,s in product(examples(),range(6)):
        for w in words():
            k=best(h,w)
            t=3+s
            p=layout(3,s,w[0])
            v=word(t,s,w)
            b=best(routes(p,h),v)
            expect=k if k and k[0]<=s else (s,t)
            assert b==(len(w)+expect[0],expect[1])
            p[t]=[]
            assert best(routes(p,h),v)==b
            total+=1
            ties+=int(k is not None and k[0]==s)
            absent+=int(k is None)
    h=[[(0,0)],[(1,0)]]
    p=layout(3,1,0)
    assert best(h,[0,1]) is None
    assert best(routes(p,h),[6,8])==(3,4)
    p[4]=[0]
    del p[3]
    assert best(routes(p,h),[6,8])==(3,0)
    assert ties and absent
    print(total,"thresholds,",ties,"ties,",absent,"absent, shortening flips 4 to 0")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="attached-3-") as folder:
        run(Path(folder))
