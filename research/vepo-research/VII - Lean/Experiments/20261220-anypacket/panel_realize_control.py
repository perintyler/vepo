"""Check concrete packet replays at two cuts for the entire population."""
from panel_controls import execute


def run(where,build=False):
    a=[(3,0),(4,0)]
    b=[(3,1),(4,1)]
    pop=[a,b,[],a+b,[(50,0),(51,1)]+a]
    src=f"""def sample : List Edges := {pop}
#eval do
  let ids := [3,4]
  let ts := Panel.select ids sample
  for t in [0,1000] do
    for g in sample do
      let bs := key ts g
      let outcomes := replays ids sample t g
      let packets := ts.map (printTest sample ids t)
      let above := packets.all fun p => p.rows.all fun u => decide (51+t < u.1)
      if outcomes != bs.map some || !above then IO.println "error" else IO.println bs
"""
    out=execute(where,src)
    assert len(out)==10 and "error" not in out and out[:5]==out[5:],out
    assert len(set(out))==3 and out[0]==out[3]==out[4],out
    print("two cuts, hidden high IDs",out)
