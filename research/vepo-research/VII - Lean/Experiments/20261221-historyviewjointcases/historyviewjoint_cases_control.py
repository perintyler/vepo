"""Adding a hit can invalidate a small budget and a new entry can restore it."""
from historyviewjoint_keep_control import execute,literal_eval


def run(where,build=False):
    code="""#eval [[],[hotT],[hotT,fill],[badHit],[badHit,fill]].map fun us =>
  let p := checkList us 0
  [p.1.toNat,p.2.2.isNone.toNat]
"""
    assert literal_eval(execute(where,code)[0])==[[1,1],[0,1],[1,1],[0,0],[1,0]]
    print("all four combinations of recognition and policy feasibility")
