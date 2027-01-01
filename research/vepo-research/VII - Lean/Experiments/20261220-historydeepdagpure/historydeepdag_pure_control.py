"""Compare through the fresh cap on the emitted graphs, with arbitrary parent subsets."""
from itertools import product
from historydeepdag_edges_control import graphs
from historylong_distance_control import schedules
from historyboth_entry_control import view


def run(where,build=False):
    count=0
    for d,h,g in graphs(where,list(range(4))):
        for fresh,rows in schedules(d):
            for x,y in product(fresh+[0,1],repeat=2):
                for w in ([x,y],[x,x,y]):
                    assert view(h+rows,w)==view(g+rows,w)
                    count+=1
    print(count,"bounded observations on printed DAGs")
