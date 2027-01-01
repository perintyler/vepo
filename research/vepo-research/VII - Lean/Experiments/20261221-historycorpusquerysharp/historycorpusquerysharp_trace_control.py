"""Execute a one-slot feasible trace and check all hit positions."""
from historycorpusquerysharp_controls import execute
from ast import literal_eval


def run(where,build=False):
    code="""#eval do
  for n in [:19] do
    let ts := sample n
    IO.println [(Compile.test ts (fun q _ => q.length) id single).toNat,
      (sequence n).length,(Numbering.hits ts).length]
"""
    rows=execute(where,code)
    for n,line in enumerate(rows):
        assert literal_eval(line)==[1,n+2,1]
    assert len(rows)==19
    print(len(rows),"cold traces accepted")
