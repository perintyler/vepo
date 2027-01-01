"""A ratio just beyond the naming space is invisible to shorter projections."""
from itertools import permutations
from historylong_distance_control import schedules
from historysharp_ratio_control import graphs
from historyboth_entry_control import view


def witness(d):
    n=d+3
    hi,lo=graphs(n-1,1)
    old=[0]*(n-1)+[1]
    assert view(hi,old)!=view(lo,old)
    fresh=list(range(100,100+n))
    rows=list(zip(fresh,old))
    assert view(hi+rows,fresh)!=view(lo+rows,fresh)
    return hi,lo


def run(where,build=False):
    count=0
    for d in range(3):
        hi,lo=witness(d)
        for fresh,rows in schedules(d):
            for n in range(d+3):
                for w in permutations([0,1]+fresh,n):
                    assert view(hi+rows,w)==view(lo+rows,w)
                    count+=1
    print(count,"bounded distinct words agree, repeated old words and larger distinct probes differ")
