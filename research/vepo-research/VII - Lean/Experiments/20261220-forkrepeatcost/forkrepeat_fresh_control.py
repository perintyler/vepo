"""Shortening the chain alone can invalidate a positive decision."""
from forkrepeat_controls import execute
from forkexit_family_control import parse,observe
from forkladder_winner_control import scores


def run(where,build=False):
    ids=[2,3,4]
    g=[(x,1) for x in ids]
    src=f"""#eval do
  let xs : Word := {ids}
  let g : Edges := {g}
  for w in [xs,marks xs 9 1 6] do
    let p := ForkRepeat.emit xs w 9 1 3
    IO.println p.inputs
    IO.println p.rows
    IO.println (ForkLadder.accept g p)
"""
    lines=iter(execute(where,src))
    words=[]
    for valid in [False,True]:
        w,rows=parse(next(lines)),parse(next(lines))
        words.append(w)
        full=g+[(x,y) for x,ps in rows for y in ps]
        mx,a,b=observe(full,w)
        assert parse(next(lines))==valid==(a[1]==b[1]==1)
        for u in [w,mx]:
            v=scores(full,u)
            assert v[1]==v[9]==2*len(u)
            assert all(c>=v[1] for x,c in v.items() if x>=9)
            if valid:
                assert all(v[x]>v[1] for x in ids)
        print(len(rows),len(w),a,b,valid)
    assert words[0]==words[1]
    print("same 15 positions, shortened chain admits a visible rival on the model")
