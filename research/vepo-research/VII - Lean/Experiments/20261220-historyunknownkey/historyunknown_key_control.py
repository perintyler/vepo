"""Compare partitions induced by old optima and by bounded sweeps."""
from itertools import combinations
from historyunknown_raw_control import tables,small,answer,distances


def run(where,build=False):
    signatures=[]
    for g,c,out in tables(where,small(),2):
        reach=[y in distances(g,x) for x,y in out]
        signatures.append(((reach,[answer(g,[x,y]) for x,y in out]),(reach,out)))
    same=checks=0
    for (p,a),(q,b) in combinations(signatures,2):
        checks+=1
        assert (p==q)==(a==b)
        same+=int(p==q)
    print(checks,"signature comparisons,",same,"coincidences")
