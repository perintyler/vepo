"""Exhaust bounded DAG cases, including paths with a visible intermediate."""
from itertools import product, combinations_with_replacement
from forkcap_dag_control import acyclic
from forklimited_controls import execute
from forklimited_plan_control import plan
from range_order_control import answer


def agrees(es,w,i):
    return answer(es,w)==((0,w[0]) if len(set(w))==1 else (len(w),i))


def run(where,build=False):
    count=matches=errors=0
    for i in range(4):
        ids=[x for x in range(4) if x!=i]
        x,y,z=ids
        options=[(x,i),(y,i),(z,i),(x,y),(y,z),(z,x),(x,4),(4,z),(y,4),(4,i)]
        tests=plan(ids,i,2,4)
        words=[w for n in range(2,5) for w in combinations_with_replacement(ids,n)]
        for bits in product([0,1],repeat=len(options)):
            g=[p for p,a in zip(options,bits) if a]
            if not acyclic(g):
                continue
            ok=all(agrees(g,w,i) for w in words)
            assert ok==all(agrees(g,w,i) for w in tests)
            count+=1
            matches+=ok
            errors+=not ok and all(agrees(g,w,i) for w in words if len(w)==2)
    assert matches and errors
    src="""#eval do
  let g := [(0,1),(2,1),(3,1),(0,2),(2,3),(9,3)]
  IO.println (prune [0,2,3] g)
  IO.println (first [0,2,3] g 4 1)
  IO.println (first [0,2,3] (prune [0,2,3] g) 4 1)
"""
    assert execute(where,src)==["[(0, 1), (2, 1), (3, 1), (0, 2), (2, 3)]","(some 2)","(some 2)"]
    print(count,"DAG checks,",matches,"equivalent,",errors,"pair-only errors")
