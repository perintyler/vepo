"""Independent BFS with repeated raw words, retaining order through maximal reduction."""
from itertools import product
from historybridge_route_control import graphs,distances
from historydirect_menu_control import observe
from historycover_gap_control import ratio


def run(where,build=False):
    cases=[([0,1],1,0),([1,0,1],0,1),([2,1,0],2,1),([1,2,2,0],1,0)]
    total=hits=0
    for (w,a,b),(hi,lo,s,c,d,l,t) in zip(cases,graphs(where,cases),strict=True):
        h={x:distances(hi,x) for x in set(w)}
        g={x:distances(lo,x) for x in set(w)}
        for n in range(7):
            for v in product(h,repeat=n):
                x,y=observe(h,v),observe(g,v)
                assert x[0]==y[0] and x[2]==y[2]
                assert (x[1]!=y[1])==(n>=2 and ratio(v,w))==(x[1]==c)
                total+=1
                hits+=int(x!=y)
    print(total,"raw and maximal DAG comparisons,",hits,"proportional switches")
