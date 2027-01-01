"""Check normalization by the reference code and boundary truncations."""
from ast import literal_eval
from historycorpusgroups_controls import execute


def run(where,build=False):
    code="""#eval do
  for m in [:8] do
    for k in [:9] do
      let r := fun x => (x+3)*k+1
      IO.println ((List.range 20).map (label (design 19 m r)))
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert rows==[[(((x+3)*k+1)^(3*k+1))%(2**m) for x in range(20)]
                  for m in range(8) for k in range(9)]
    print(len(rows),"normalized designs")
