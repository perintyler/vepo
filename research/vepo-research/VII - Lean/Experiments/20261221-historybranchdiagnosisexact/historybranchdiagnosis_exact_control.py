"""Require a non-neighbor of the hit. Exercise an acquired complement."""
from historybranchdiagnosis_output_control import execute,literal_eval


def run(where,build=False):
    code="""#eval do
  for n in [3,4,16,64] do
    let s : Pattern n := fun i => decide (i.val = 0)
    let a := HistoryBranchCompact.seed s
    let b := HistoryBranchAugment.add a [invert s]
    for ts in [a,b] do
      let output := [none,some false,some true].map fun b =>
        if HistoryBranchDiagnosis.passes b ts then none else HistoryBranchDiagnosis.find b ts
      IO.println (output.map fun (x : Option (Pattern n)) =>
        Option.getD (x.map HistoryGroupPanel.pack) (2^n))
"""
    rows=iter(map(literal_eval,execute(where,code)))
    for n in (3,4,16,64):
        assert next(rows)==[1<<n,(1<<n)-2,(1<<n)-2]
        assert next(rows)==[1<<n,2,2]
    assert next(rows,None) is None
    print("eight non-neighbor diagnostics through width 64")
