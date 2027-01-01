"""A one-edge alias can corrupt printed answers even with bounded exposed paths."""
from forkslots_controls import execute
from forkexit_family_control import parse,observe,outcome
from range_sheet_control import distances


def run(where,build=False):
    ids=[2,3,4]
    baseline=[(x,1) for x in ids]
    old=baseline+[(20,2)]
    assert [distances(old,x) for x in ids]==[distances(baseline,x) for x in ids]
    src=f"""#eval do
  let g : Edges := {old}
  let p := ForkSlots.packet {ids} 5 1 2
  IO.println p.rows
  IO.println p.inputs
  IO.println (trim g 5)
  IO.println (ForkLadder.report g p)
  IO.println (ForkLadder.report (trim g 5) p)
  IO.println (ForkLadder.accept g p)
  IO.println (ForkSlots.accept {ids} 5 1 2 g)
"""
    lines=execute(where,src)
    rows,w,filtered=map(parse,lines[:3])
    assert filtered==baseline and w[3]==20
    ext=[(x,y) for x,ps in rows for y in ps]
    for j,g in enumerate([old,filtered]):
        m,f,b=observe(g+ext,w)
        assert lines[3+j]==f"(some ({m}, ({outcome(f)}, {outcome(b)})))"
        assert b[1]==[2,1][j]
    assert lines[5:]==["false","true"]
    print("One unrelated source 20 changes the reduced winner from 1 to 2 without trimming.")
