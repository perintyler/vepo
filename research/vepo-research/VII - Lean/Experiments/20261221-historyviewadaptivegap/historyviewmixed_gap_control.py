"""Compare fixed versus adaptive reduced samples at a single permitted peak."""
from historyviewmixed_controls import execute
from historyviewadaptive_paths_control import literal_eval


def run(where,build=False):
    rows=list(map(literal_eval,execute(where,"""#eval do
  for n in [2:7] do
    let m := 2^(2^n-1)
    IO.println [(HistoryReducedPair.packedReduced n true m).length,
      (HistoryAdaptiveReduced.packed n false true m).length]
""")))
    assert rows==[[1,2**n] for n in range(2,7)]
    print("Peak-only minima",rows)
