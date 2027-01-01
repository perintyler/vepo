"""Verify both budget certificates on a failing and a passing capacity."""
from historyviewjoint_keep_control import execute,literal_eval


def run(where,build=False):
    code="""#eval do
  for b in [:5] do
    for m in [:2] do
      let p := HistoryViewRepair.report (some true) [oldT] [] HistoryGroupPanel.pack oldT
        (ViewBatch.room m) b
      IO.println [[p.1.1.toNat,(p.2.map List.length).getD 99],p.1.2.map HistoryGroupPanel.pack]
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert len(rows)==10
    for i,([ok,z],xs) in enumerate(rows):
        b=i//2
        assert ok==(b>=3) and z==(99 if i%2 else 0)
        assert len(set(xs))==len(xs)==min(3,b+1) and set(xs)<={1,2,4}
    print("ten reports including concurrent failures and empty cores")
