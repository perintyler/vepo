"""Realize a proportional survivor word with spare IDs on one chain."""
from collections import Counter
from math import gcd


def reduced(w):
    f=Counter(w)
    g=gcd(*f.values())
    return [i for i in f for _ in range(f[i]//g)]


def padding(u,w,d):
    sites=list(dict.fromkeys(w))
    names=list(dict.fromkeys(u))
    v=reduced(w)
    n=min(d,len(names))
    if len(v)>n or len(names)>n+len(sites):
        return None
    fresh=list(range(100,100+n))
    tips=fresh[:len(v)]
    chain=[tips[0]]+fresh[len(v):]+[v[0]]
    edges=list(zip(chain,chain[1:]))+list(zip(tips[1:],v[1:],strict=True))
    f=dict(zip(names,fresh+sites[:len(names)-n],strict=True))
    return [f[i] for i in u],edges,tips


def examples():
    for w in [[0,1],[1,0,1,0],[1,1,0],[1,0,2],[1,2,0,2],[0,1,0,0,1,0]]:
        for n in range(2,9):
            u=[n-1,0,n-1]+list(range(n))
            for d in range(7):
                yield d,u,w,padding(u,w,d)


def run(where,build=False):
    yes=no=0
    for d,u,w,test in examples():
        if test is None:
            no+=1
            continue
        v,e,tips=test
        assert len(set(v))==len(set(u))
        assert len(e)==len(set(x for x,_ in e))<=d
        assert len(tips)==len(reduced(w))
        yes+=1
    print(yes,"valid constructions,",no,"width or budget failures")
