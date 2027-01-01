"""Route decomposition allows loops and cycles."""
from itertools import product
from historyterminal_bit_control import distances,subsets


def run(where,build=False):
    ids=range(3)
    edges=list(product(ids,repeat=2))
    total=0
    for g in subsets(edges):
        old=[distances(g,x) for x in ids]
        for a,b in edges:
            for x in ids:
                new=distances(g+[(a,b)],x)
                for y in ids:
                    via=old[x].get(a,99)+1+old[b].get(y,99)
                    assert new.get(y,99)==min(old[x].get(y,99),via)
                    total+=1
    print(total,"insertions with ordered endpoints")
