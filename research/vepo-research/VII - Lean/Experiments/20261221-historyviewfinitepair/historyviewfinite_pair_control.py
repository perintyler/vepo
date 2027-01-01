"""Compare fixed heterogeneous key judgments with the independent oracle."""
from historyviewfinite_keys_control import execute,intro,adequate,product,literal_eval


def run(where,build=False):
    code=intro+"""#eval do
  for m in [:16] do
    IO.println ((List.range 16).map fun l => (HistoryFiniteComparison.pair (sampled l) (readMask m)
      (fun x => x 0) (fun x => HistoryGroupPanel.pack x / 2)).toNat)
"""
    rows=list(map(literal_eval,execute(where,code)))
    for m,l in product(range(16),repeat=2):
        assert rows[m][l]==adequate([i for i in range(4) if l>>i&1],(0,1,0,1),(0,0,1,1),m)
    print("256 Boolean to Nat key comparisons")
