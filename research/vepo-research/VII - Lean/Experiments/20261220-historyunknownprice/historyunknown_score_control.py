"""Supply ID tables to the executable Lean reader without old answers."""
from ast import literal_eval
from historyunknown_raw_control import tables,small,answer
from historyunknown_controls import execute


def read(where,graphs):
    src="""def trial (c x y : Nat) (fs gs : List Nat) : IO Unit := do
  let f := fun k => fs[k]?.getD 999
  let g := fun k => gs[k]?.getD 999
  IO.println ((HistoryUnknown.infer c x y f g).getD (999,999))
#eval do
"""
    expected=[]
    for g,c,out in tables(where,graphs):
        for (x,y),row in out.items():
            src+=f"  trial {c} {x} {y} {row} {out[y,x]}\n"
            expected.append(answer(g,[x,y]) or (999,999))
    actual=list(map(literal_eval,execute(where,src)))
    assert actual==expected
    return len(actual),actual.count((999,999))


def run(where,build=False):
    n,a=read(where,small())
    assert 0<a<n==384
    print(n,"ordered pairs, including",a,"absent")
