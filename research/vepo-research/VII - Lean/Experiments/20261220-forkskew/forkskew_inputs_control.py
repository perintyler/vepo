"""Verify ordered maxima, raw multiplicities and printed winners."""
from forkskew_controls import execute
from forkexit_family_control import parse,observe,outcome


pre="""def readSkew (ids : Word) (g : Edges) (t i h : Nat) : IO Unit := do
  let p := ForkSkew.packet ids t i h
  IO.println p.inputs
  IO.println p.rows
  IO.println (ForkLadder.report (ForkSlots.trim g t) p)
  IO.println (ForkSkew.run ids t i h g)
"""


def batch(where,cases):
    src=pre+"#eval do\n"
    for ids,g,t,i,h in cases:
        src+=f"  readSkew {ids} {g} {t} {i} {h}\n"
    lines=iter(execute(where,src))
    answers=[]
    for ids,g,t,i,h in cases:
        w,rows=parse(next(lines)),parse(next(lines))
        n=len(ids)
        c=min(h,t-n)
        total=max(2*n,n*(c-n+1)+sum(i<x for x in ids))
        assert len(w)==total and len(rows)==2+2*n+3*max(n,c-2)
        ext=[(x,y) for x,ps in rows for y in ps]
        es=[(x,y) for x,y in g if max(x,y)<t]+ext
        mx,a,b=observe(es,w)
        assert mx==list(dict.fromkeys(w))[n:]
        extra=[a for x,a in zip(ids,w[:n],strict=True) if x>i and n<c]
        assert w==w[:n]*max(1,c-n)+mx+extra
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
    for xs,i in [([2,3],1),([6,2,4],3),([2,4,6],7)]:
        for h in [2,5,99]:
            cases.append((xs,[(x,i) for x in xs],9,i,h))
    assert all(t[0] for t in batch(where,cases))
    print(len(cases),"packets with ordered maxima")
