"""One class can preserve a winner ID while losing its cost entirely."""
from historyshape_controls import execute
from historycaps_lift_control import winner


def run(where,build=False):
    worlds=[{3:{1:step,2:step},4:{}} for step in [1,7]]
    src="""#eval do
  for n in List.range 8 do
    let w := List.replicate n 3
    IO.println (w.map (mark 10 3 4)).eraseDups
"""
    assert execute(where,src)==["[]"]+["[4]"]*7
    for k in range(2,8):
        assert [winner(h,[3]*k) for h in worlds]==[(k,1),(7*k,1)]
        assert all(winner(h,[4]*k) is None for h in worlds)
        for h in worlds:
            h[5]={5:0,1:h[3][1]+1,2:h[3][2]+1}
            assert winner(h,[5]*k)==(0,5)
    print("visible tie, absence and repeated fresh self observed for six lengths")
