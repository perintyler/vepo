"""The reduced reference contains a constant question."""
from historyviewcanonical_force_control import execute,words,minimal,model,partition,covers
from historyviewfinite_keys_control import subsets


def run(where,build=False):
    ref=words(where,"reducedPool",3)
    req=minimal(where,3,2)
    graphs=[model(3,x) for x in range(8)]
    rows=[partition(graphs,w,2,list(range(7))) for w in ref]
    good=[]
    for js in subsets(len(ref)):
        pool=[rows[j] for j in js]
        if all(covers(pool,p) for p in req):
            good.append(len(pool))
    assert sorted(good)==[7,8]
    print("Only the constant row can be omitted among 256 reduced sublists")
