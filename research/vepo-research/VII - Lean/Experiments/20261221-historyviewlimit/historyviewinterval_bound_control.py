"""Check the old-only cutoff with tails longer than the old trace."""
from historyviewinterval_depth_control import execute


def run(where,build=False):
    code="""#eval do
  for ts in [[[]],previous,records] do
    for k in [1,4,8] do
      for u in [[a0,a1] ++ List.replicate k a0,List.replicate k a0] do
        for d in [:6] do
          IO.println (accepts ts [u] id (ts.headD []) SingletonTrace.enough d).toNat
"""
    rows=list(map(int,execute(where,code)))
    assert rows==[not hit or d<m for m in [0,1,2] for k in [1,4,8]
                  for hit in [True,False] for d in range(6)]
    print(len(rows),"bounds including zero and a strict final step")
