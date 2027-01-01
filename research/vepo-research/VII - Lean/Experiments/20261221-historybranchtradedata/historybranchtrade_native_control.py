"""Compare projected frontiers with the two-budget law."""
from historybranchraw_native_control import project
from historybranchtrade_front_control import frontier,expected


def run(where,build=False):
    order,graphs=project()
    rows=list(frontier(3,order,graphs))
    assert all(b==expected(3,j,s,q) for j,s,q,b in rows)
    assert (0,1,1,7) in rows and (0,1,2,5) in rows
    print(len(rows),"projected budget comparisons")
