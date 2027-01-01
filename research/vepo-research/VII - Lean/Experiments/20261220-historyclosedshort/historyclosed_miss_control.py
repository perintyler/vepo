"""All short probes collide, including self-pairs."""
from itertools import product
from historyclosed_detect_control import emit,answer


def run(where,build=False):
    cases=list(product(range(2),range(2),range(1,4)))
    changes=[]
    for (x,y,k),ext in zip(cases,emit(where,cases),strict=True):
        a=answer(ext,[x,100])[1]
        b=answer(ext+[(0,1)],[x,100])[1]
        if a!=b:
            changes.append((x,y,k))
    assert changes==[(0,1,3)]
    print(len(cases),"probes. The first difference is",changes)
