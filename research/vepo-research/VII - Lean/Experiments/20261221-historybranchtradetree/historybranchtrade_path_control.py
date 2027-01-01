"""Simulate both budgets on all target and alternative paths."""
from historybranchtrade_menus_control import menus
from historybranchrawtest_budget_control import decide
from historybranchjoint_pair_control import model


def run(where,build=False):
    count=short=0
    for n,s,a,b in menus(where,6):
        graphs=[model(n,t) for t in range(2**n)]
        for j,ws in [(1,a),(2,b)]:
            for t,h in enumerate(graphs):
                ok,k=decide(ws,graphs[s],h,j)
                size=sum(map(len,ws[:k]))
                assert ok==(s==t) and k<=len(ws) and size<=n+len(b)
                if ok:
                    assert k==len(ws) and size==n+len(b)
                short+=size<n+len(b)
                count+=1
    print(count,"paths,",short,"shorter than target")
