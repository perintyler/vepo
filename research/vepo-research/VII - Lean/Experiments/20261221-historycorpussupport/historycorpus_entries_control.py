"""Check successful support with repetitions, error payloads and both flags."""
from historycorpus_controls import execute
from itertools import product
from ast import literal_eval


def run(where,build=False):
    code="""def event (x : Nat) : Event Nat Nat :=
  (if x/2<2 then .ok (x/2) else .error (x/2-2),x%2==1)
#eval do
  for a in [:8] do
    for b in [:8] do
      for c in [:8] do
        IO.println (Support.entries [[event a,event b],[],[event c]])
"""
    rows=execute(where,code)
    for triple,line in zip(product(range(8),repeat=3),rows,strict=True):
        assert literal_eval(line)==[x//2 for x in triple if x<4]
    print(len(rows),"support lists over two keys, two errors and both flags")
