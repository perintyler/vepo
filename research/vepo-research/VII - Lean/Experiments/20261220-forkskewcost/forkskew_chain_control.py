"""One fewer chain rank flips the raw answer for either tie direction."""
from forkskew_controls import execute
from forkexit_family_control import parse,observe,distances
from forkladder_winner_control import scores


def run(where,build=False):
    xs=[2,4,6]
    for i in [1,3,7]:
        g=[(x,i) for x in xs]
        src=f"""#eval do
  for w in [({xs} : Word),layers {xs} 9 6] do
    let p := ForkSkew.emit {xs} w 9 {i} 2
    IO.println p.inputs
    IO.println p.rows
    IO.println (ForkLadder.accept {g} p)
"""
        lines=iter(execute(where,src))
        words=[]
        for ok in [False,True]:
            w,rows=parse(next(lines)),parse(next(lines))
            words.append(w)
            full=g+[(a,b) for a,ps in rows for b in ps]
            mx,a,b=observe(full,w)
            assert parse(next(lines))==ok==(a[1]==b[1]==i)
            assert b==(6,i)
            v=scores(full,w)
            for x,t in zip(xs,mx,strict=True):
                assert distances(full,t)[x]==7+int(ok)
                assert v[x]-v[i]==int(ok)-int(i<x)
            assert all(c>=v[i] for y,c in v.items() if y>=9)
            print(i,len(rows),len(w),a,b,ok)
        assert words[0]==words[1]
