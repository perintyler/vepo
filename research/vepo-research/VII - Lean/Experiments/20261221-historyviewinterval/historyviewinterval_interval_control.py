"""Two traces can force preview while the added one limits it."""
from historyviewinterval_depth_control import family,execute,literal_eval


def intervals(where,a,b):
    code=family(a,b)+"""#eval do
  for k in [:4] do
    for us in [[],moreT k] do
      IO.println (depths (baseT k) us id (turn k goalA) SingletonTrace.enough)
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert rows==[[d for d in range(k+4) if (a==b or d>k) and (not ext or d<=1)]
                  for k in range(4) for ext in [False,True]]
    return len(rows)


def run(where,build=False):
    code="""#eval [0,1,2].map fun d =>
  (Compile.test longer (old id d mergeOne) id SingletonTrace.enough).toNat
"""
    assert literal_eval(execute(where,code)[0])==[1,0,1]
    print(intervals(where,0,1)+intervals(where,0,0),"intervals and compression gap")
