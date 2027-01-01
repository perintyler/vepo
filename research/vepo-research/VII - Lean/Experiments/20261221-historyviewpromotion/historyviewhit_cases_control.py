"""Compute the zero-depth and aliased-hit counterexamples."""
from historyviewhit_key_control import execute,literal_eval


def run(where,build=False):
    code="""#eval [costs [coldT],costs [coldT,hotT],costs [oldT],costs [oldT,newT]]
#eval [0,1].map fun d =>
  (ViewInterval.accepts [coldT] [hotT] HistoryGroupPanel.pack coldT SingletonTrace.enough d).toNat
#eval [(ViewInterval.accepts [oldT] [newT] (fun _ => 0) oldT SingletonTrace.enough 1).toNat,
  (ViewInterval.accepts [oldT] [newT] HistoryGroupPanel.pack oldT SingletonTrace.enough 1).toNat]
"""
    values,zero,aliases=map(literal_eval,execute(where,code))
    assert zero==aliases==[1,0]
    assert values[:2]==[[0]*3,[1]*3] and [l[-1] for l in values[2:]]==[3,6]
    print("counterexample costs",values)
