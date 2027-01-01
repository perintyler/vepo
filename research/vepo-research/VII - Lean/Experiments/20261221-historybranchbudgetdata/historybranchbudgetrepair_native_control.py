"""Replay every bounded repair of budget one on projected triples."""
from historybranchbudgetrepair_steps_control import outputs
from historybranchsize_native_control import observed,project,closures,constraints,complete


def run(where,build=False):
    order,gs=project()
    tables=[constraints(3,order,gs),closures(3,order,gs,1),closures(3,order,gs,2)]
    counts=[0]*3
    for n,d,a,rows in outputs(where,3,[1]):
        if n==3:
            for i,((ok,*xs),need) in enumerate(zip(rows[0],observed(tables,d,a),strict=True)):
                assert set(xs)<=need and ok==(len(need)<=1)
                if ok:
                    assert len(xs)<=1 and complete(tables[i],d,a.union(xs))
                else:
                    assert len(set(xs))==2
                counts[i]+=ok
    print("projected budget-one success counts",counts)
