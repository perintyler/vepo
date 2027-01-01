"""Compare required projected alternatives with acquired-neighbor reports."""
from historybranchboundary_exact_control import rows
from historybranchsize_native_control import observed,project,closures,constraints


def run(where,build=False):
    order,gs=project()
    tables=[constraints(3,order,gs),closures(3,order,gs,1),closures(3,order,gs,2)]
    count=0
    for n,d,a,p in rows(where):
        if n==3:
            for x,m in zip(p,observed(tables,d,a),strict=True):
                assert (x in m) if m else x==8
                count+=1
    print(count,"projected neighbor checks")
