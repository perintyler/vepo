"""Enumerate overlapping, empty and repeated groups, testing each column."""
from itertools import product
from historycorpusdag_edges_control import graph
from historycorpusdag_codes_control import profiles
from historyfrontiertags_tags_control import subsets


def menus(sites,m):
    return product(map(set,subsets(sites)),repeat=m)


def run(where,build=False):
    count=0
    for n,m in product(range(5),range(4)):
        sites=range(1,n+1)
        graphs=list(map(graph,range(n+1)))
        for groups in menus(sites,m):
            rows=profiles(graphs,sites,0,groups)
            columns=[tuple(i in group for group in groups) for i in sites]
            assert (len(set(rows))==n+1)==(all(map(any,columns)) and len(set(columns))==n)
            count+=1
    print(count,"all-ready panel comparisons")
