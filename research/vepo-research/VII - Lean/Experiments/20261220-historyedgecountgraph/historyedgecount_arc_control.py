"""Arbitrary-length chain probes over single-arc alternatives."""
from itertools import permutations,product
from historyunknown_raw_control import emit,answer


def run(where,build=False):
    keys=list(product(range(4),range(4),range(1,9)))
    rows=dict(zip(keys,emit(where,keys),strict=True))
    count=0
    for i,j in permutations(range(4),2):
        changes=[]
        for (x,y,k),ext in rows.items():
            old=answer(ext,[x,100])[1]
            new=answer(ext+[(i,j)],[x,100])[1]
            if old!=new:
                changes.append((x,y,k))
            count+=1
        assert changes==[(i,j,k) for k in range(2+int(i<j),9)]
    print(count,"single arc probes")
