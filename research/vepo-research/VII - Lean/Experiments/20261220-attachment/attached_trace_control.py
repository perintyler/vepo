"""Enumerate paths with missing, non-diagonal and multiple old lengths."""
from itertools import product
from pathlib import Path
import os
import tempfile


from attached_legal_control import layout


def routes(p,h):
    r={i:set(v) for i,v in enumerate(h)}
    for x in sorted(p):
        r[x]={(x,0)}|{(c,n+1) for y in p[x] for c,n in r[y]}
    return r


def examples():
    values=[[],[(0,0)],[(1,1),(2,0)],[(0,1),(2,1),(2,4)]]
    return product(values,repeat=2)


def run(where,build=True):
    npaths=stem=low=0
    B=3
    for h,(s,a) in product(examples(),product(range(6),range(2))):
        t=B+s
        p=layout(B,s,a)
        before=routes({z:xs if z>t else [] for z,xs in p.items() if z>=t},h)
        after=routes(p,h)
        for x in before:
            assert before[x]<=after[x]
            for c,n in after[x]-before[x]:
                assert (x>=t and c<t)
                k=min(d for z,d in before[x] if z==t)
                if c>=B:
                    assert n==k+t-c and k<n
                    stem+=1
                else:
                    assert n>=k+s+1 and (x==t or n>=s+2)
                    low+=1
                npaths+=1
    assert npaths and stem and low
    print(npaths,"extra paths,",stem,"stem,",low,"old endpoints")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="attached-2-") as folder:
        run(Path(folder))
