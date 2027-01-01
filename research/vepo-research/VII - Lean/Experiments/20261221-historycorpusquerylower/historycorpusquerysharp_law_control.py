"""An omitted coordinate always conflates its alternative with the reference."""
from historycorpusquerysharp_controls import execute
from ast import literal_eval


def run(where,build=False):
    rows=execute(where,"""#eval do
  for n in [:20] do
    let qs := List.range n
    for i in [:n] do
      let u := qs.erase i
      IO.println [assign n qs (i+1),assign n u (i+1),assign n (u++u) (i+1)]
""")
    assert len(rows)==190
    assert all(literal_eval(s)==[1,0,0] for s in rows)
    print(len(rows),"omission and duplication controls")
