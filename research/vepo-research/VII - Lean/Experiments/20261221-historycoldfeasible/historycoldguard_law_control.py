"""Brute force resident policies independent of backwards propagation."""
from historycoldguard_forced_control import graph,samples,extras,product,guard


def feasible(paths,cap):
    st,es=graph(paths)
    keys={x for _,(x,_),_ in es if x is not None}
    states=[set(p) for p in product([*keys,None],repeat=cap)]
    states={frozenset(p-{None}) for p in states}
    labels={s for seq,_ in paths for s in seq}
    for vals in product(states,repeat=len(labels-st)):
        p={s:set() for s in st}
        p.update(zip(labels-st,vals))
        if all((not hit or x in p[s]) and p[t]<=p[s]|{x} for s,(x,hit),t in es):
            return True
    return False


def run(where,build=False):
    count=0
    for paths in samples():
        for add in extras():
            ok=guard(paths,add)
            for cap in range(3):
                assert feasible(paths+add,cap)==(feasible(paths,cap) and ok)
                count+=1
    print(count,"enumerated policy decisions")
