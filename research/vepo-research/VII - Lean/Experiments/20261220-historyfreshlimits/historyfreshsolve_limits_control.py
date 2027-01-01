"""A concrete separating extension can be reused after enlarging the budget."""
from historydeep_distance_control import fork,schedules
from historydeep_binary_control import probe
from historyboth_entry_control import view
from itertools import product


def run(where,build=False):
    total=0
    for d in range(3):
        h,g=fork(d+3)
        for names,rows in schedules(d):
            for w in product([0,1]+names,repeat=2):
                assert view(h+rows,list(w))==view(g+rows,list(w))
                total+=1
        rows,w=probe(d+3)
        size=len({a for a,_ in rows})
        assert size>d and view(h+rows,w)!=view(g+rows,w)
        big,bigger=fork(size+1)
        assert view(big+rows,w)==view(bigger+rows,w)
    print(total,"source agreements and three separations outside the horizon")
