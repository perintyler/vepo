"""A failed answer can hide an actual policy transfer failure."""
from historycapacity_systems_control import cases,profile,transfers,accepted,product


def run(where,build=False):
    ps=list(map(profile,cases()))
    rows=[accepted(c) for c in product(range(3),range(3),product(range(2),repeat=2))]
    count=vacuous=0
    for i,j,correct in product(range(len(ps)),range(len(ps)),[False,True]):
        transfer=all(not (correct and row[i]) or (correct and row[j]) for row in rows)
        ok=transfers(ps[i],ps[j])
        assert transfer==(not correct or ok)
        vacuous+=int(transfer and not ok)
        count+=1
    assert vacuous
    print(count,"joint verdicts,",vacuous,"vacuous policy comparisons")
