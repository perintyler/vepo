"""Old unreachable edge can start at an apparently fresh vertex."""
from historyanswers_controls import execute
from historyanswers_ids_control import report


def run(where,build=False):
    lines=execute(where,"""#eval do
  IO.println (play hidden collision)
  IO.println (play [] collision)
  IO.println (WalkLayers.observe hidden [3,4])
  IO.println (WalkLayers.observe [] [3,4])""")
    assert lines==[report(es,w) for w in [[1,2],[3,4]] for es in [[(1,2)],[]]]
    assert lines[0]!=lines[1] and lines[2]==lines[3]
    print("collision",lines[:2],"renamed",lines[2])
