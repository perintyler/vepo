"""Check ties and deletions for every three-port vector of small exit lengths."""
from itertools import product
from forkexit_family_control import distances,family


def nearest(g,t,ids):
    d=distances(g,t)
    return {x for x in ids if x in d and all(d[x]<=d.get(y,d[x]) for y in ids)}


def run(where,build=False):
    ids=[2,3,4]
    w,replies=family(where,ids,5,1,3)
    g=replies[0][0]
    assert [nearest(g,y,ids) for y in w]==[{x} for x in ids]+[set(ids)-{x} for x in ids]
    n=ties=0
    for lengths in product(range(4),repeat=3):
        edges=[]
        for x,length in zip(ids,lengths,strict=True):
            if length:
                path=[20]+[30+3*x+z for z in range(length-1)]+[x]
                edges.extend(zip(path,path[1:]))
        best=nearest(edges,20,ids)
        links=[(x,1) for x in ids]
        cost=distances(edges+links,20).get(1)
        for x in ids:
            after=distances(edges+[p for p in links if p[0]!=x],20).get(1)
            assert (cost!=after)==(best=={x})
            ties+=len(best)>1 and x in best
            n+=1
    assert ties
    print(n,"edge deletions including",ties,"ties")
