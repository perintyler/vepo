"""Read back the packed membership masks of explicit Lean panels."""
from ast import literal_eval
from historycorpusgroups_controls import execute


def run(where,build=False):
    src="""#eval do
  for n in [:12] do
    for m in [:6] do
      for a in [:n+2] do
        IO.println [n,m,a,label (design n m id) a]
"""
    rows=list(map(literal_eval,execute(where,src)))
    expected=[[n,m,a,a%(2**m) if a<=n else 0]
              for n in range(12) for m in range(6) for a in range(n+2)]
    assert rows==expected
    print(len(rows),"packed masks including high sites and overflow")
