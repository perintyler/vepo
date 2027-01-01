"""Check the complete union of allowed one-class partitions."""
from historyviewfinite_controls import execute
from historyviewtriple_select_control import scripts,queries,subsets,literal_eval,adequate,product
from historyviewfiber_two_control import ranks

intro="""attribute [local instance] HistoryMenuCatalog.bitDec
def readMask (m : Nat) (x : Pattern 2) := Nat.testBit m (HistoryGroupPanel.pack x)
def sampled (m : Nat) := (cube 2).filter (readMask m)
"""


def allowed(keys,m,limited):
    return [p for p in keys if not limited or
            all(p.count(p[x])==1 for x in range(4) if m>>x&1)]


def run(where,build=False):
    code=intro+"""#eval do
  for m in [:16] do
    for b in [false,true] do
      let ks := HistoryFiniteComparison.keys b (readMask m) (extra true) (probes ++ [[]])
      IO.println (ks.map fun (k : Pattern 2 → Option (Pattern 2)) => (cube 2).map fun x => ((k x).map HistoryGroupPanel.pack).getD 4)
"""
    rows=list(map(literal_eval,execute(where,code)))
    ref=scripts(queries(True))
    for row,(m,b) in zip(rows,product(range(16),[False,True]),strict=True):
        thin={k for k in allowed(ref,m,b) if sum(k.count(i)>1 for i in set(k))<=1}
        assert set(map(ranks,row))==thin
    print("32 permitted families including a duplicate probe")
