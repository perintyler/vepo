"""Re-evaluate marked extensions using ordered keys from a disposable fixture."""
from historybranchraw_native_control import project
from historycoldreset_positive_control import compare


def run(where,build=False):
    order,_=project()
    for d in range(3):
        rows=[compare(order[i],order[(i+1)%5],d) for i in range(5)]
        assert all(bool(z)==(d==0) for _,z in rows)
        print(d,sum(c for c,_ in rows),"projected policy applications")
