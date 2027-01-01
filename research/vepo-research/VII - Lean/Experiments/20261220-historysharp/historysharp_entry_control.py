"""Enumerate unary chains and projections of retained IDs."""
from itertools import combinations
from historyboth_entry_control import schedules,view


def project(edges,word):
    parent=dict(edges)
    for i in word:
        while i in parent:
            i=parent[i]
        if i>=5:
            return None
        yield i


def run(where,build=False):
    n=0
    for edges in schedules():
        for size in range(1,6):
            for labels in combinations([0,1,5,6,7],size):
                for old in [[],[(1,0)]]:
                    top=view(edges+old,labels)[0]
                    dest=list(project(edges,top))
                    if len(dest)!=len(top):
                        continue
                    for x in top:
                        if x<2:
                            assert dest.count(x)==1
                    n+=1
    assert n>500
    print(n,"total projections through chains on independent or comparable old sites")
