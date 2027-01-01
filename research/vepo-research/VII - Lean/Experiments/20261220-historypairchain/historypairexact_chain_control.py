"""Read the actual parent rows of the Lean chain in topological order."""
from historypairexact_controls import execute
from historyschedule_order_control import valid
from ast import literal_eval


def emit(where,cases):
    src="""def chain (x y d : Nat) : IO Unit := do
  let w := List.range' 101 (d-1)
  IO.println (HistorySchedule.rows (test 100 x y w) (w.reverse ++ [100]))
#eval do
"""
    src+="".join(f"  chain {x} {y} {d}\n" for x,y,d in cases)
    for line,(x,y,d) in zip(execute(where,src),cases,strict=True):
        rows=literal_eval(line)
        assert len(rows)==d and valid(list(set([x,y])),rows)
        assert len(rows[-1][1])==2 and all(len(ps)==1 for _,ps in rows[:-1])
        yield [(i,j) for i,ps in rows for j in ps]


def run(where,build=False):
    from walk_local_control import distances
    cases=[(x,y,d) for x,y in [(0,1),(1,0)] for d in range(1,34)]
    for edges,(x,y,d) in zip(emit(where,cases),cases,strict=True):
        m=distances(edges,100)
        assert m[x]==d and m[y]==1
    print(len(cases),"Lean chains, direct and long distances verified")
