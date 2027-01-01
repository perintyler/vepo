"""Recover Lean's canonical groups and check the entire target-specific strategy."""
from ast import literal_eval
from historybranchadaptive_controls import execute
from historybranchclass_quiet_control import model,sites,view,group,words


def menus(where,bound):
    code=f"""#eval do
  for n in [:{bound+1}] do
    for m in [:2^n] do
      let s : Pattern n := fun i => Nat.testBit m i.val
      IO.println ((menu s).map fun g => HistoryGroupPanel.pack g)
"""
    rows=iter(map(literal_eval,execute(where,code)))
    for n in range(bound+1):
        for s in range(2**n):
            yield n,s,next(rows)
    assert next(rows,None) is None


def trial(n,s,gs,h):
    trace=[]
    for g in gs:
        w=sites(n,g)
        trace.append(w)
        if (not g or view(h,w)[2]==1)!=(not s&g):
            return False,trace
    return True,trace


def run(where,build=False):
    count=short=0
    for n,s,gs in menus(where,6):
        for t in range(2**n):
            yes,path=trial(n,s,gs,model(n,t))
            assert yes==(s==t) and len(path)<=len(gs)
            if yes:
                assert len(path)==len(gs)
            short+=len(path)<len(gs)
            count+=1
    assert short
    print(count,"decisions,",short,"early stops")
