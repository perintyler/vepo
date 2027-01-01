"""Exhaust the one-bit additions and independently check both decisions."""
from historyviewjoint_keep_control import execute,literal_eval


def check(where,a,b):
    code=f"""def oneKey (p : Fin 1 → Bool) := if p 0 then {b} else {a}
#eval do
  for m in [none,some false,some true] do
    for us in [[],[hotT],[fill],[badHit],[hotT,fill],[hotT,badHit],[badHit,fill],
            [hotT,fill,badHit]] do
      for capacity in [:2] do
        for budget in [:2] do
          let c := ViewBatch.room capacity
          let r := HistoryViewRepair.report m [coldT] us oneKey coldT c budget
          IO.println [r.1.1.toNat,r.1.2.length,r.2.isNone.toNat,
            (wins m [coldT] us oneKey coldT c budget).toNat]
"""
    rows=list(map(literal_eval,execute(where,code)))
    expected=[]
    for _ in range(3):
        for hot,fill,bad in [(0,0,0),(1,0,0),(0,1,0),(0,0,1),(1,1,0),(1,0,1),(0,1,1),(1,1,1)]:
            for c in range(2):
                for budget in range(2):
                    need=int((hot or bad) and not fill)
                    feasible=not bad and (not hot or c>0)
                    expected.append([need<=budget,need,feasible,need<=budget and feasible])
    assert rows==expected
    return len(rows)


def run(where,build=False):
    print(check(where,0,1)+check(where,0,0),"joint decisions including aliases")
