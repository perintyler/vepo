"""Check that the only informative cases have proper nonempty leaf-parent sets."""
from historybranchbias_lists_control import choices,favors,append,view,product,branches
from historybranchhidden_controls import execute
from ast import literal_eval


def run(where,build=False):
    code="""#eval do
  for n in [:8] do
    for q in List.finRange n do
      IO.println (HistoryBranchPair.pairWord q)
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert rows==[[i,n+3] for n in range(8) for i in range(2,n+2)]
    assert [sum(favors(p) and len(p)<n+1 for p in choices(n)) for n in range(5)]==[0,0,2,6,14]
    print(len(rows),"pair words and proper parent masks")
