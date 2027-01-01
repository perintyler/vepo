"""Compare the executable rule with an independent graph criterion."""
from forkpool_pair_control import call, pre, check, member
from forkpool_lower_control import subsets
from forkpool_controls import execute
from range_order_control import answer
from graphlib import TopologicalSorter, CycleError
from itertools import permutations


def dag(g):
    t=TopologicalSorter()
    for a,b in g:
        t.add(a,b)
    try:
        t.prepare()
        return True
    except CycleError:
        return False


def run(where,build=False):
    ids=[2,3,4]
    edges=[(x,i) for i in (1,0) for x in ids]+[(2,3),(3,4)]
    gs=list(subsets(edges))
    cases=[(ids,g,5,1,3) for g in gs]
    yes=0
    for start in range(0,len(gs),64):
        chunk=cases[start:start+64]
        lines=iter(execute(where,pre+"#eval do\n"+"".join(call(*p) for p in chunk)))
        for p in chunk:
            result=check(lines,*p)
            assert result==member(ids,p[1],1)
            yes+=result
        assert not list(lines)
    # One old query suffices on the two-port, one-hidden DAG domain.
    old=[1,2]
    tiny=[g for g in subsets(list(permutations([0,1,2],2))) if dag(g)]
    assert all((answer(g,old)==(2,0))==member(old,g,0) for g in tiny)
    print(len(gs),yes,len(tiny),"small DAGs outside the two-query lower assumptions")
    assert yes==4 and len(tiny)==25
