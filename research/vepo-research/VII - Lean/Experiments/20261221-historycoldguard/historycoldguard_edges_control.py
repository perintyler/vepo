"""Tiny fixed-label trace graphs. Each path has one more label than event."""
from itertools import product


def graph(paths):
    starts=set()
    edges=set()
    for labels,events in paths:
        assert len(labels)==len(events)+1
        starts.add(labels[0])
        edges.update(zip(labels,events,labels[1:]))
    return starts,edges


def samples():
    events=list(product((0,1,None),(False,True)))
    for labels in product(range(2),repeat=3):
        for es in product(events,repeat=2):
            yield [(labels,es)]


def extras():
    for x in (0,1,None):
        for pair in product(range(2),repeat=2):
            yield [(pair,((x,False),))]


def run(where,build=False):
    n=0
    for paths in samples():
        starts,edges=graph(paths)
        for add in extras():
            st,arcs=graph(add)
            assert graph(paths+add)==(starts|st,edges|arcs)
            assert all(not hit for _,(_,hit),_ in arcs)
            n+=1
    print(n,"single-edge unions")
