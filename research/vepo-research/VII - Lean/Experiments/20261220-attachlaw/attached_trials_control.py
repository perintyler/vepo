"""Check repeated inputs by cloning, and the unary obstruction."""
from itertools import product
from pathlib import Path
import os
import tempfile


from attached_price_control import best, layout, routes, word, words, examples


def clone(B,s,w):
    p=layout(B,s,w[0])
    v=word(B+s,s,w)
    k=max(p)+1
    tips=list(range(k,k+len(v)))
    p.update({x:[y] for x,y in zip(tips,v,strict=True)})
    return p,tips


def graphs():
    return [[[(0,0),(2,d)],[(1,0),(2,d)]] for d in (1,2)]


def run(where,build=True):
    total=separated=0
    for w,s in product(words(),range(6)):
        p,tips=clone(3,s,w)
        assert len(set(tips))==len(w) and set(tips).isdisjoint(y for v in p.values() for y in v)
        v=word(3+s,s,w)
        for h in examples():
            r=routes(p,h)
            assert all(x==y or all(c!=x for c,_ in r[y]) for x,y in product(tips,repeat=2))
            n,c=best(r,v)
            assert best(r,tips)==(n+len(w),c)
            total+=1
        separated+=len({best(routes(p,h),tips)[1] for h in graphs()})>1
    assert separated
    unary=0
    for parents in product(*([0,1]+list(range(3,x)) for x in range(3,7))):
        p={i:[y] for i,y in enumerate(parents,3)}
        leaves=set(p)-set(parents)
        rs=[routes(p,h) for h in graphs()]
        for a,b in product(leaves,repeat=2):
            if a<b:
                assert len({best(r,[a,b])[1] for r in rs})==1
                unary+=1
    print(total,"cloned words,",separated,"separating binary cases,",unary,"unary agreements")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="attached-4-") as folder:
        run(Path(folder))
