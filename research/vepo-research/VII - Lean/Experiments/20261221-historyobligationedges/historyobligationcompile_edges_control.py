"""Retain starts with no arcs, raw labels and repeated parallel transitions."""
from historyobligationcompile_graph_control import walks,extract


def run(where,build=False):
    a=((0,0),(2,1))
    b=((1,0),(10,0),(1,1))
    ts=[(),a,b,a,()]
    cases=[(t,n) for t in [[],[()],ts,ts[::-1],ts*2] for n in [1,2,7]]
    walks(where,cases)
    assert extract([()],7)==([0],[])
    assert len(set(extract(ts,1)[1]))==5
    assert extract([a],7)[1][-1][1]==0
    print(len(cases),"corpora and tag counts, with empty starts and parallel arcs")
