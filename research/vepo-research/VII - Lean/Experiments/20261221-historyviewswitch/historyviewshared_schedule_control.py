"""Compare mixed simulations with the exact unseen-to-seen condition."""
from historyviewshared_common_control import valid,execute,literal_eval,family


def schedule(where,a,b):
    code=family(a,b)+"""def originalT := [keyLeft,waitFor,goalA]
def shortT := [keyLeft,waitFor]
#eval do
  let p := joint [originalT] [shortT] id originalT SingletonTrace.enough
  for i in [:5] do
    for j in [:5] do
      let g := select [originalT] id originalT (fun q _ => if q.length<2 then i else j)
      for t in [originalT,shortT] do
        IO.println ((List.range (t.length+1)).map fun k => p (g (t.take k) (t.drop k)))
      IO.println (Compile.test [originalT,shortT] g id SingletonTrace.enough).toNat
"""
    rows=iter(map(literal_eval,execute(where,code)))
    u=[(a,False),(None,False)]
    invalid=0
    for i in range(5):
        for j in range(5):
            assert valid(u+[(a,True)],next(rows))
            fixed=valid(u,next(rows))
            direct=next(rows)
            assert fixed==direct==(i<=1 or j>0)
            if i<=j+1:
                assert fixed
            invalid+=int(not fixed)
    assert next(rows,None) is None and invalid==3
    return 25


def run(where,build=False):
    print(schedule(where,0,1),"pairs of depths including three failures")
