"""Compare complete Lean reports with independent breadth-first evaluations."""
from ast import literal_eval
from historyanswers_controls import execute
from historyanswers_ids_control import report
from historyprobe_input_control import edges


def read(where,cases):
    src="""def out (k m n : Nat) (t s : List Word) : IO Unit := do
  match HistoryCertificate.atCap k m n t s with
  | none => IO.println "[]"
  | some (p,r) =>
    IO.println p.ids
    IO.println p.bound
    IO.println p.high
    IO.println p.low
    IO.println r.schedule
    IO.println r.query
    let (x,y) := reports (p,r)
    IO.println x
    IO.println y
    IO.println (ids x == ids y)
#eval do
"""
    calls="".join(f"  out {k} {m} {n} {t} {s}\n" for k,m,n,t,s in cases)
    it=iter(execute(where,src+calls))
    for k,m,n,t,s in cases:
        old=literal_eval(next(it))
        if not old:
            yield None
            continue
        bound,h,g,rows,q=(literal_eval(next(it)) for _ in range(5))
        assert all(i>=bound for i,_ in rows)
        extra=edges(old,h,rows,q,n)
        actual=next(it),next(it)
        assert actual==(report(h+extra,q),report(g+extra,q))
        assert next(it)=="false"
        yield actual
    assert not list(it)


def run(where,build=False):
    pair=[0,1]
    split=[0,0,1]
    tri=[7,3,1]
    cases=[(2,0,1,[split],[tri]),(2,3,1,[pair],[tri]),
           (2,1,2,[tri],[tri]),(2,0,0,[],[tri])]
    for result in read(where,cases):
        assert result
        print("matched",result)
