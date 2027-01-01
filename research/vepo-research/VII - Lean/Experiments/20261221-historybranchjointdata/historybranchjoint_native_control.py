"""Joint projected observations on every three-leaf target."""
from historybranchraw_native_control import project
from historybranchjoint_budget_control import strategies,joint


def run(where,build=False):
    order,gs=project()
    count=0
    for n,s,ws in strategies(where,3):
        if n!=3:
            continue
        words=[[order[x] for x in w] for w in ws]
        rows=[[joint(h,w) for w in words] for h in gs]
        assert rows.count(rows[s])==1
        if s.bit_count()==1:
            for k in [1,2]:
                assert sum(r[0][k]==rows[s][0][k] for r in rows)>1
        count+=len(rows)
    print(count,"projected joint comparisons")
