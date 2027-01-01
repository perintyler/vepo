"""Depth zero and existential depth see the same forced set under quiet probes."""
from historyviewbundle_fixed_control import decisions,subsets


def run(where,build=False):
    cases=subsets(4)+[[i,i,j] for i in range(4) for j in range(4)]
    rows=decisions(where,[[0,1,2,3],[1,1,2,2],[3,0,2,1]],
                   [[0,5,0,1,2,3],[3,4,1,2,2,2],[4,6,3,0,2,1]],cases,True)
    print(len(rows),"four-way cut tests")
