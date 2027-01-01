"""Verify ordered maxima, raw multiplicities and printed winners."""
from forkrepeat_controls import execute
from forkexit_family_control import parse,observe,outcome


pre="""def readRepeat (ids : Word) (g : Edges) (t i h : Nat) : IO Unit := do
  let p := ForkRepeat.boundedPacket ids t i h
  IO.println p.inputs
  IO.println p.rows
  IO.println (ForkLadder.report (ForkSlots.trim g t) p)
  IO.println (ForkRepeat.run ids t i h g)
"""


def batch(where,cases):
    src=pre+"#eval do\n"
    for ids,g,t,i,h in cases:
        src+=f"  readRepeat {ids} {g} {t} {i} {h}\n"
    lines=iter(execute(where,src))
    answers=[]
    for ids,g,t,i,h in cases:
        w,rows=parse(next(lines)),parse(next(lines))
        m=max(len(ids),min(h,t-len(ids))-int(max(ids)<i))
        assert len(w)==(m-len(ids)+2)*len(ids) and len(rows)==2+2*len(ids)+3*m
        ext=[(x,y) for x,ps in rows for y in ps]
        es=[(x,y) for x,y in g if max(x,y)<t]+ext
        mx,a,b=observe(es,w)
        assert mx==w[-len(ids):]
        assert w==w[:len(ids)]*(m-len(ids)+1)+mx
        assert len(set(w))==2*len(ids) and len(dict(rows))==len(rows)
        assert next(lines)==f"(some ({mx}, ({outcome(a)}, {outcome(b)})))"
        ok=parse(next(lines))
        assert ok==(a[1]==b[1]==i)
        print(ids,t,i,h,len(w),a,b,ok)
        answers.append((ok,ext,w,mx))
    assert not list(lines)
    return answers


def run(where,build=False):
    cases=[]
    for xs,i in [([2,3],1),([4,2,3],1),([4,2,3],7),([2,3,4,6],1)]:
        for h in [2,5,99]:
            cases.append((xs,[(x,i) for x in xs],10,i,h))
    assert all(t[0] for t in batch(where,cases))
    print(len(cases),"packets with ordered maxima")
