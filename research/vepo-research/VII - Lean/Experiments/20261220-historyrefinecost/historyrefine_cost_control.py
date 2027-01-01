"""Test full-width budgets and all-uniform exceptions."""
from historyinterface_cap_control import project
from historyrefine_policy_control import covers,main


def run(where,build=False):
    n=0
    for k in range(2,5):
        ws=[list(range(d))+[0]*r for d in range(k,5) for r in range(4)]
        for i,w in enumerate(ws):
            for v in ws[i:]:
                ps=project([w,v],k)
                peaks={q for q in ps if all(not covers(p,q) for p in ps-{q})}
                assert peaks==main(ps,k)
                assert all(any(covers(p,q) for p in peaks) for q in ps)
                n+=1
    assert main(project([[0,1,2]],3),3)=={(1,1,1)}
    assert main(project([[0,1,2],[0,1,2,1]],3),3)=={(1,1,2)}
    print(n,"wide two-word cases, retaining balance only when needed")
