"""Each selected operation separates exactly one positive index."""
from historycorpusquerysharp_controls import execute
from ast import literal_eval


def run(where,build=False):
    lines=execute(where,"""#eval do
  for x in [:40] do
    IO.println ((List.range 42).map (fun q => (answer x q).toNat))
""")
    assert len(lines)==40
    for x,line in enumerate(lines):
        assert literal_eval(line)==[int(x==q+1) for q in range(42)]
    print("40 profiles with two redundant columns")
