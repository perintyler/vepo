"""Check demands at every old cut against singleton contributions."""
from itertools import combinations
from ast import literal_eval
from historyviewbatch_controls import execute


def subsets(keys):
    return [list(v) for n in range(len(keys)+1) for v in combinations(keys,n)]


def family(keys):
    return f"""def inputKeys : List Nat := {keys}
def suppliedT := inputKeys.map ViewBatch.get
def extensions (xs : List Nat) := xs.map fun i => suppliedT ++ [ViewFirst.request i]
def groups : List (List Nat) := {subsets(keys)}
"""


def run(where,build=False):
    keys=[0,1,2]
    code=family(keys)+"""#eval do
  for xs in groups do
    let p := ViewLoop.resident [suppliedT] (extensions xs) id 0 id (observe id 0 [] suppliedT)
    for i in [:4] do
      IO.println (p (observe id 0 (suppliedT.take i) []))
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert list(map(sorted,rows))==[[x for x in xs if x<i] for xs in subsets(keys) for i in range(4)]
    print(len(rows),"per-cut unions of demands")
