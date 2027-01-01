"""One hidden deletion detects the threshold for a single zero-parent word."""
from historyhorizon_reach_control import separates
from historybudgetdag_controls import execute


def run(where,build=False):
    g=[(0,2),(3,1)]
    h=g+[(2,3)]
    words=[[0,1],[0,0,1],[0,1,2],[2,4,1,5],[6,0,1,0,2,4]]
    src=f"""def words : List Word := {words}
#eval do
  for w in words do
    IO.println ((minimum 2 0 [w] [w]).getD 100)"""
    for row,w in zip(execute(where,src),words,strict=True):
        for d in range(5):
            assert separates(h,g,[0,1],w,d)==(int(row)<=d)
    print("25 single-deletion checks at and around the minimum")
