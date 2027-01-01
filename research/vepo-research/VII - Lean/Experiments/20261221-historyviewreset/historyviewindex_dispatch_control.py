"""Compare executable dispatch to direct membership including error views."""
from historyviewindex_cuts_control import execute,small,setup,views,literal_eval


def run(where,build=False):
    code=setup()+"""#eval do
  for d in [:3] do
    for t in traces do
      let g := dispatch [t] id d clock 0
      for u in traces do
        IO.println ((ViewIndex.index [u] id d).map g)
"""
    rows=list(map(literal_eval,execute(where,code)))
    ts=small()[0]
    assert rows==[[len(q) if (q,y) in views(t,d) else 0 for q,y in views(u,d)]
                  for d in range(3) for t in ts for u in ts]
    print(len(rows),"dispatch rows")
