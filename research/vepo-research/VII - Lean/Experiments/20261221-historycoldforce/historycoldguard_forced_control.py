"""Check forced-label invariance even when singleton edges share endpoints."""
from historycoldguard_edges_control import graph,samples,extras,product


def forced(paths):
    _,edges=graph(paths)
    out={(s,x) for s,(x,hit),_ in edges if hit and x is not None}
    while True:
        prev={(s,k) for s,(x,_),t in edges for u,k in out if u==t and x!=k}
        if prev<=out:
            return out
        out|=prev


def guard(paths,add):
    old=forced(paths)
    return all(not any(l==s or (l==t and k!=x) for l,k in old)
               for s,(x,_),t in graph(add)[1])


def run(where,build=False):
    count=0
    for paths in samples():
        for x,y in product(extras(),repeat=2):
            add=x+y
            if guard(paths,add):
                assert forced(paths+add)==forced(paths)
                count+=1
    print(count,"guarded edge pairs")
