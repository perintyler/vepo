"""Compare all three decisions with finite projected collision tests."""
from historybranchaugment_native_control import project,closures,complete
from historybranchhierarchy_projection_control import constraints
from historybranchcompact_flips_control import execute,inputs,generated,literal_eval


def run(where,build=False):
    order,gs=project()
    tables=[constraints(3,order,gs),closures(3,order,gs,1),closures(3,order,gs,2)]
    rows=execute(where,generated("(HistoryBranchCompact.run ts).map Bool.toNat"))
    count=0
    for (n,d,a),row in zip(inputs(),rows,strict=True):
        if n==3:
            assert literal_eval(row)==[complete(table,d,a) for table in tables]
            count+=1
    print(count,"projected verdict triples")
