"""New internal ranks cannot outscore the common source, even at rank zero."""
from itertools import permutations
from forkslots_controls import execute
from forkslots_line_control import road
from forkexit_family_control import parse,observe,outcome
from forkladder_winner_control import scores


pre="""def readSlot (ids : Word) (g : Edges) (t i h : Nat) : IO Unit := do
  let p := ForkSlots.packet ids t i h
  IO.println p.inputs
  IO.println p.rows
  IO.println (ForkLadder.report (trim g t) p)
  IO.println (ForkSlots.accept ids t i h g)
"""


def batch(where,cases):
    src=pre+"#eval do\n"
    for ids,g,t,i,h in cases:
        src+=f"  readSlot {ids} {g} {t} {i} {h}\n"
    lines=iter(execute(where,src))
    answers=[]
    for ids,g,t,i,h in cases:
        w,rows=parse(next(lines)),parse(next(lines))
        m=max(len(ids),min(h,t-len(ids))-int(max(ids)<i))
        assert len(w)==len(ids)+m and len(rows)==2+2*len(ids)+3*m
        ext=[(x,y) for x,ps in rows for y in ps]
        es=[(x,y) for x,y in g if max(x,y)<t]+ext
        mx,a,b=observe(es,w)
        assert mx==w[len(ids):]
        assert next(lines)==f"(some ({mx}, ({outcome(a)}, {outcome(b)})))"
        ok=parse(next(lines))
        assert ok==(a[1]==b[1]==i)
        print(ids,t,i,h,len(w),a,b,ok)
        answers.append((ok,ext,w,mx))
    assert not list(lines)
    return answers


def run(where,build=False):
    ids=[1,4,7]
    free=[0,2,5,6]
    g=road(ids,free,1,7,3)
    ((ok,ext,w,mx),)=batch(where,[(ids,g,8,3,30)])
    assert not ok
    for seq in permutations(free):
        es=road(ids,list(seq),1,7,3)+ext
        for word in [w,mx,w+[w[0]],mx*2]:
            totals=scores(es,word)
            assert all(totals[c]==totals[1]+k*len(word) for k,c in enumerate(seq,1))
    print("384 strict losses to port 1 including repeated inputs and rank-zero competitors")
