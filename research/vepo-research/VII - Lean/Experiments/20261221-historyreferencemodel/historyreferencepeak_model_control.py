"""Evaluate hints with an explicit inverse even for noncontiguous IDs."""
from ast import literal_eval
from itertools import permutations
from historyreferencepeak_controls import execute


def check(where,orders):
    src="""def runHint (ids : List Nat) : IO Unit := do
  let F := fun i => ids[i]?.getD 999
  let h := HistoryPeak.hint F ids.idxOf ids.length
  IO.println (ids.map (fun x => (h x).getD 999))
#eval do
"""+"".join(f"  runHint {ids}\n" for ids in orders)
    for ids,line in zip(orders,execute(where,src),strict=True):
        assert literal_eval(line)==[ids[-1] if i+3==len(ids) else 999 for i in range(len(ids))]


def run(where,build=False):
    orders=[list(p) for n in range(6) for p in permutations([2,11,4,18,8][:n])]
    check(where,orders)
    print(len(orders),"orders with valid hints")
