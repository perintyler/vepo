"""Check the finite outsider criterion for all pairs in the synthetic readers."""
from historyviewtriple_controls import execute
from historyviewfiber_two_control import pairs,product,literal_eval,coordinates,adequate,subsets


def queries(e):
    return coordinates(2)+[(0,1,1,0) if e else (0,0,0,0)]


def run(where,build=False):
    for e in [False,True]:
        code=f"""#eval do
  for x in cube 2 do
    IO.println ((cube 2).map fun y =>
      (HistoryTripleSample.check (extra {str(e).lower()}) probes x y).toNat)
"""
        actual=list(map(literal_eval,execute(where,code)))
        ps=pairs(queries(e))
        assert actual==[[int((min(x,y),max(x,y)) in ps) for y in range(4)] for x in range(4)]
        print(e,len(ps),"two-element fibers")
