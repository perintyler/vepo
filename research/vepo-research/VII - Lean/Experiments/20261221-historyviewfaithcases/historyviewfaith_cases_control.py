"""Compare an empty reply vector with one legal separating word."""
from historyviewfaith_need_control import execute,literal_eval


def run(where,build=False):
    code="""#eval [[],oneWord].map fun ws =>
  let r := compareMenu ws
  [r.1.toNat,r.2.1.toNat,r.2.2.isNone.toNat]
"""
    assert literal_eval(execute(where,code)[0])==[[1,0,0],[1,1,1]]
    print("empty and one-word diagnostics")
