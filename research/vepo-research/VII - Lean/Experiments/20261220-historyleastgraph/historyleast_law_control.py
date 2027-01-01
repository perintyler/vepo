"""Compare the solver basis width with the true minimum failure width."""
from ast import literal_eval
from historyleast_controls import execute


def run(where,build=False):
    rows=execute(where,"""open HistorySolver
#eval IO.println (tests 3 [[0,1,2]])
#eval IO.println ((narrowest [[0,1]] [[0,1,2]]).getD [])
#eval IO.println ((List.range 5).map fun k =>
  if accept k [[0,1]] [[0,1,2]] then 1 else 0)""")
    ws,v,ok=map(literal_eval,rows)
    assert ws and all(len(set(w))==3 for w in ws)
    assert len(set(v))==2 and ok==[1,1,0,0,0]
    print("basis widths",[len(set(w)) for w in ws],"least width",len(set(v)),ok)
