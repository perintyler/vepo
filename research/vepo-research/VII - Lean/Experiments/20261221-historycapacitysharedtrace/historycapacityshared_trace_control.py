"""Recovery of exactly the hit keys at different observation depths."""
from historyobligations_language_control import graph
from historyobligations_graph_control import forced,product
from historypreview_compare_control import language


def run(where,build=False):
    count=0
    for errors,n in product([True,False],range(5)):
        ts=language((1,0,(0,0)),(0,1),n,errors)
        keys={k for t in ts for k,b in t if b}
        for d in range(n+1):
            size,g,starts=graph(ts,d)
            assert set().union(*forced(size,g))==keys
            count+=1
    print(count,"observed graphs, identical hit alphabet per corpus")
