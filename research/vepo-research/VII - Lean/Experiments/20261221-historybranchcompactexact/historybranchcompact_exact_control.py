"""Exercise histories too wide for full cube scans."""
from historybranchcompact_controls import execute
from ast import literal_eval


def run(where,build=False):
    code="""#eval do
  for n in [0,1,2,10,32,64] do
    for k in [0,1,n/2,n] do
      let s : Pattern n := fun i => decide (i.val < k)
      IO.println ((HistoryBranchCompact.run (seed s)).map Bool.toNat)
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert rows==[[1,int(k==0 or k>=n),int(k==0 or k>=n)]
                  for n in [0,1,2,10,32,64] for k in [0,1,n//2,n]]
    print(len(rows),"seeds through width 64")
