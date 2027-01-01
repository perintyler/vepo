"""Recover the entire exposed route table, including nonshortest lengths."""
from historyclosed_detect_control import probes,detect,graphs
from itertools import combinations


def paths(g,x):
    return {(x,0)}|{(y,k+1) for i,j in g if i==x for y,k in paths(g,j)}


def run(where,build=False):
    qs=probes(where,4)
    count=0
    for g in graphs(4):
        arcs=detect(g,qs)
        for k in range(1,5):
            for ids in combinations(range(4),k):
                if any(x in ids and y not in ids for x,y in g):
                    continue
                local=[(x,y) for x,y in arcs if x in ids and y in ids]
                assert all(paths(local,x)==paths(g,x) for x in ids)
                count+=1
    assert count==3007
    print(count,"closed exposures, all route rows recovered")
