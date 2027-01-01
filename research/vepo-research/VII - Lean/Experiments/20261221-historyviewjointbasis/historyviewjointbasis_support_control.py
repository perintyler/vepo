"""Compute joint question partitions using centered probes on the modeled graphs."""
from historyviewjointbasis_controls import execute
from historyviewprincipal_cones_control import partition,covers,model,literal_eval,combinations_with_replacement


def words(where,expr,n):
    return literal_eval(''.join(execute(where,f"#eval {expr} {n}")))


def read(where,expr,n,mode=0):
    graphs=[model(n,x) for x in range(2**n)]
    return [partition(graphs,w,mode,list(range(n+4))) for w in words(where,expr,n)]


def run(where,build=False):
    for n in range(4):
        rows=read(where,"poolFor",n)
        assert len(rows)==2*2**n
        assert rows[:2**n]==read(where,"poolFor",n,2)[:2**n]
        print(n,len(set(rows)),"joint partitions")
