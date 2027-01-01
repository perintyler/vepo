"""Check that every required Boolean row is forced, even with alternatives."""
from historyviewcanonical_controls import execute
from historyviewprincipal_cones_control import model,partition,covers,literal_eval,combinations_with_replacement


def words(where,expr,n):
    return literal_eval(''.join(execute(where,f"#eval {expr} {n}")))


def minimal(where,n,mode):
    graphs=[model(n,x) for x in range(2**n)]
    order=list(range(n+4))
    queries=words(where,"rawList" if mode==1 else "redList",n)
    return [partition(graphs,w,mode,order) for w in queries]


def run(where,build=False):
    for mode in [1,2]:
        graphs=[model(3,x) for x in range(8)]
        keys={partition(graphs,w,mode,list(range(7))) for d in range(7)
              for w in combinations_with_replacement(range(7),d)}
        req=minimal(where,3,mode)
        assert set(req)<=keys
        for p in req:
            assert not covers(keys-{p},p)
        print(mode,len(keys),"bounded rows,",len(req),"unavoidable")
