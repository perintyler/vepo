"""Check reports on a finite policy family including successful transfers."""
from itertools import product
from historyanswers_paths_control import read
from historybudget_curve_control import prediction


def run(where,build=False):
    pp=[[],[[1,1]],[[0,1]],[[0,1,0]],[[1,2,3]]]
    total=failed=0
    for m,n in product(range(3),repeat=2):
        cases=[(2,m,n,t,s) for t,s in product(pp,repeat=2)]
        for case,r in zip(cases,read(where,cases),strict=True):
            assert (r is None)==prediction(*case)
            total+=1
            failed+=r is not None
    print(total,"solver comparisons,",failed,"pairs with both complete reports checked")
