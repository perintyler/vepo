"""The forced sets coincide with the pointwise intersection of all policies."""
from historyobligations_graph_control import models,forced,small


def run(where,build=False):
    total=0
    for g in small():
        policies=list(models(2,g,[],(2,2,(1,1))))
        if not policies:
            continue
        least=[set.intersection(*col) for col in zip(*policies)]
        assert least==forced(2,g) and tuple(least) in policies
        total+=1
    print(total,"least policies including cycles")
