"""Vary natural weights including zero and exhaust small capacities."""
from historyviewbatch_single_control import execute,subsets,family


def weighted(where,keys):
    code=family(keys)+"""#eval do
  for m in [:4] do
    for b in [:6] do
      for xs in groups do
        let c : Cap Nat := ⟨m,b,fun i => i%3⟩
        IO.println (testAny [suppliedT] (extensions xs) id suppliedT c).toNat
"""
    rows=list(map(int,execute(where,code)))
    assert rows==[len(set(xs))<=m and sum(k%3 for k in set(xs))<=b
        for m in range(4) for b in range(6) for xs in subsets(keys)]
    return len(rows)


def run(where,build=False):
    print(weighted(where,[0,1,2])+weighted(where,[0,1,1]),"weighted batches including duplicates")
