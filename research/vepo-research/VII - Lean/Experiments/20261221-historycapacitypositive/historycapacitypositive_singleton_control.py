"""A fixed singleton pair separates every insufficient weight ceiling."""
from itertools import product
from historyresidence_budget_control import fits


def run(where,build=False):
    count=0
    for m in range(6):
        for slots,size,w in product(range(3),range(m,m+3),product(range(m+1),repeat=2)):
            c=(slots,size,w)
            assert fits(c,[0])==fits(c,[1])
            count+=1
        c=(1,m,(0,m+1))
        assert fits(c,[0]) and not fits(c,[1])
    print(count,"singleton pairs plus six sharp failures")
