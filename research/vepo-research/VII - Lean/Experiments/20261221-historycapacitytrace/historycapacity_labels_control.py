"""Compare the direction of all-budget implication under more preview."""
from historycapacity_systems_control import profile,transfers,product
from historyobligations_language_control import graph
from historypreview_compare_control import language


def run(where,build=False):
    tests=0
    strict=0
    for errors,n in product([False,True],range(5)):
        ts=language((1,0,(0,0)),(0,1),n,errors)
        systems=[profile(graph(ts,d)) for d in range(n+1)]
        for i,j in product(range(n+1),repeat=2):
            if i<=j:
                assert transfers(systems[i],systems[j])
                strict+=int(not transfers(systems[j],systems[i]))
                tests+=1
    assert strict
    print(tests,"preview comparisons,",strict,"strict")
