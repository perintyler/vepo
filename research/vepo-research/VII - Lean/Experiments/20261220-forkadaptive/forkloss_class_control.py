"""Check membership and the effect of using too small a horizon."""
from forkloss_controls import execute


def run(where,build=False):
    src="""#eval do
  for g in [[(1,0),(2,0)],[(1,0),(2,0),(1,3),(3,2)],[],[(1,0),(2,3),(3,0)]] do
    IO.println (ForkLoss.accepts [1,2] 3 0 2 g)
    IO.println ((WalkLayers.compare g (graph [1,2] 3 0) [1,2]).isNone)
  let g := [(1,0),(2,0),(1,3),(3,2)]
  IO.println (ForkLoss.accepts [1,2] 3 0 1 g)
  IO.println (ForkLoss.read [1,2] g [1,2,3])
  IO.println (ForkLoss.read [1,2] g [1])
  IO.println (ForkLoss.read [1,2] g [1,2])
  IO.println (ForkLoss.read [1,2] g [1,2,2])
"""
    out=execute(where,src)
    print(out)
    assert out==["true"]*2+["false"]*6+["true","none","none","(some (0, 2))","(some (2, 2))"]
    print("understating h masks the visible crossing, off-domain words give none")
