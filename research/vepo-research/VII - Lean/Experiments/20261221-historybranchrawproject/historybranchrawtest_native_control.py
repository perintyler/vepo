"""Use acquired ranks with the synthetic graph family for each target."""
from historybranchraw_native_control import project
from historybranchrawtest_scan_control import plans
from historybranchrawtest_budget_control import decide


def run(where,build=False):
    order,graphs=project()
    count=errors=0
    for n,s,ws in plans(where,3):
        if n!=3:
            continue
        mapped=[[order[x] for x in w] for w in ws]
        for t,h in enumerate(graphs):
            ok,k=decide(mapped,graphs[s],h)
            assert ok==(s==t)
            assert k<=len(mapped)==int(s!=0)+int(s!=7)
            errors+=decide(mapped,graphs[s],h,2)[0]!=(s==t)
            count+=1
    assert errors
    print(count,"projected paths,",errors,"reduced errors")
