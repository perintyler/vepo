"""Exercise port overlap, directed cycles, and a collision at the new root."""
from forkgate_controls import execute
from range_order_control import answer


def run(where,build=False):
    worlds=[[(1,0),(2,0)],[(1,0),(2,3),(3,0)],[(1,0),(2,0),(1,2),(2,1)],
            [(1,0),(2,0),(1,1),(0,1)],[],[(1,3),(2,3),(3,0),(0,3)]]
    words=[[1,2],[1,2,1],[1,1],[2,1,2,2]]
    src=f"""#eval do
  for es in {worlds} do
    for w in {words} do
      for r in [true,false] do
        IO.println (WalkLayers.verify es (make r 5 0 w))
  let p := make false 5 0 [2,1]
  IO.println (WalkLayers.verify detour p)
  IO.println (WalkLayers.verify (detour++[(5,0)]) p)
"""
    values=execute(where,src)
    expected=["(some "+str(answer(g,w)==(len(w),0)).lower()+")"
              for g in worlds for w in words for _ in range(2)]
    print(values)
    assert values==expected+["(some false)","(some true)"]
    print("48 packet answers, adding old source 5 flips the detour at T=5")
