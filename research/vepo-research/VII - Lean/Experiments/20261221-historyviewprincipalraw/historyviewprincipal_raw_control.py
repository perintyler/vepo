"""Check bounded repeated input histories against the Lean probe list."""
from historyviewprincipal_cones_control import execute,model,partition,menu,covers,combinations_with_replacement


def check(where,mode,expression,n=3):
    pool=menu(where,n,expression,mode)
    graphs=[model(n,x) for x in range(2**n)]
    order=list(range(n+4))
    rows={partition(graphs,w,mode,order) for d in range(6) for w in combinations_with_replacement(order,d)}
    assert all(covers(pool,k) for k in rows)
    print(len(rows),"distinct partitions covered through length five")


def run(where,build=False):
    check(where,1,"rawPool")
