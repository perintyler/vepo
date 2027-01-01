"""Enumerate corrupted reports and both error masks independently."""
from itertools import product
from pathlib import Path
import os
import tempfile


from attached_trials_control import best, routes, clone, graphs


def bits(B):
    for s in (1,2,3,4):
        p,tips=clone(B,s,[0,1])
        assert min(p)>=B
        yield tuple(int(best(routes(p,h),tips)[1]==2) for h in graphs())


def run(where,build=True):
    rows=list(bits(3))
    assert rows==[(0,0),(1,0),(1,0),(1,1)]
    assert list(bits(100))==rows
    universe=list(product(range(2),repeat=len(rows)))
    cases=collisions=0
    for a,b in product(universe,repeat=2):
        collide=any(all((a[i] or z==l) and (b[i] or z==r)
                        for i,((l,r),z) in enumerate(zip(rows,report,strict=True)))
                    for report in universe)
        assert collide==all(l==r or a[i] or b[i] for i,(l,r) in enumerate(rows))
        collisions+=collide
        cases+=1
    assert collisions and collisions<cases
    print(cases,"mask pairs,",collisions,"ambiguous, same bits above label cutoff")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="attached-5-") as folder:
        run(Path(folder))
