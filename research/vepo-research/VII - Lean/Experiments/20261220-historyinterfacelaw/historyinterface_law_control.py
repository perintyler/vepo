"""Find the least failing cap and check every smaller test space."""
from historyinterface_cap_control import project
from historyinterface_controls import execute


def run(where,build=False):
    assert execute(where,"#eval (List.range 6).map fun d => width (List.range d)")==["[0, 1, 2, 3, 4, 5]"]
    policies=[[],[[0,1]],[[0,0,1]],[[0,1,2]],[[0,0,0,1]],[[0,1,2,3]],[[0,0,1],[0,0,0,1]],[[0,0,1,2]]]
    tables=[[project(p,k) for k in range(5)] for p in policies]
    seen=set()
    for p in tables:
        for q in tables:
            miss=p[-1]-q[-1]
            d=min(map(len,miss),default=5)
            seen.add(d)
            assert all((p[k]<=q[k])==(k<d) for k in range(5))
    assert seen=={2,3,4,5}
    print("64 ordered pairs, observed thresholds 2,3,4 and no failure")
