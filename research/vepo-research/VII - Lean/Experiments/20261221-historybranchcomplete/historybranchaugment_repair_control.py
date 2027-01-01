"""Verify cold extensions preserve the original successful hits."""
from historybranchaugment_controls import execute
from historybranchaugment_output_control import literal_eval


def run(where,build=False):
    code="""#eval do
  let ts := HistoryBranchCorpus.sample
  for b in [false,true] do
    let xs := missing b ts
    for l in [xs,xs++xs] do
      let z := HistoryBranchAugment.add ts l
      IO.println ([Cache.Numbering.hits z,Cache.Support.entries z,missing b z].map fun (vs : List (Pattern 2)) => vs.map HistoryGroupPanel.pack)
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert rows==[[[1,3],[1,3,2,1,3]+l,[]] for l in [[],[],[0],[0,0]]]
    print(rows)
