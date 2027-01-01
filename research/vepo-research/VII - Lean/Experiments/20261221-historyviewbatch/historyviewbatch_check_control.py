"""Test the any-depth cutoff with unmarked traces, unknown hits and errors."""
from historyviewbatch_single_control import subsets,execute


def run(where,build=False):
    ss=subsets(range(5))
    code=f"""def subsetIndices : List (List Nat) := {ss}
def alternatives : List (List (Event Nat Unit)) := [extra 0,extra 1,[a0],[a1],[(.error (),true)]]
#eval do
  for m in [:3] do
    for xs in subsetIndices do
      let us := (xs : List Nat).map fun i => alternatives[i]?.getD []
      IO.println (testAny [ViewFirst.pair] us id ViewFirst.pair (room m)).toNat
"""
    rows=iter(map(int,execute(where,code)))
    for m in range(3):
        decisions={tuple(xs):next(rows) for xs in ss}
        for xs in ss:
            assert decisions[tuple(xs)]==all(decisions[tuple(ys)] for ys in subsets(xs) if len(ys)<=m+1)
            assert decisions[tuple(xs)]==(len(set(xs)&{0,1})<=m and not set(xs)&{3,4})
    assert next(rows,None) is None
    print(3*len(ss),"batches compared with all bounded subbatches")
