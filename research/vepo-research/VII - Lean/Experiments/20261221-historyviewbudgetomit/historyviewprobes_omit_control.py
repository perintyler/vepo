"""Check all four omissions in the exhibited two-key family."""
from historyviewprobes_suite_control import execute,literal_eval


def run(where,build=False):
    code="""#eval do
  for v in [outcomes [0,1] id destCode, outcomes [0,1,2,3] sourceCode destCode,
            outcomes [0] id id, outcomes [1] id id] do
    IO.println (v.map Bool.toNat)
  IO.println [(ViewProbes.compare [0] [0] permit id id).toNat,
    (ViewProbes.compare [0] [0,1] permit id id).toNat]
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert sorted(rows[:4])==[[int(i!=j) for i in range(4)] for j in range(4)]
    assert rows[4]==[1,0]
    print("Four separate omitted-position failures and a false pass with common omissions")
