"""Compare the two cutoffs with and without returns to a visible port."""
from forkreturn_controls import execute
from forkexit_family_control import parse,observe,outcome


pre="""def readReturn (ids : Word) (g : Edges) (t i h : Nat) : IO Unit := do
  let p := ForkReturn.plan ids t i h
  IO.println p.inputs
  IO.println p.rows
  IO.println (ForkLadder.report (ForkSlots.trim g t) p)
  IO.println (ForkReturn.run ids t i h g)
"""


def batch(where,cases):
    src=pre+"#eval do\n"
    for ids,g,t,i,h in cases:
        src+=f"  readReturn {ids} {g} {t} {i} {h}\n"
    lines=iter(execute(where,src))
    answers=[]
    for ids,g,t,i,h in cases:
        w,rows=parse(next(lines)),parse(next(lines))
        n=len(ids)
        c=h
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


def loop(xs,i,free,y):
    path=[i]+free+[y]
    return [(x,i) for x in xs]+list(zip(path,path[1:]))


def run(where,build=False):
    xs=[2,4,6]
    i=3
    t=8
    star=[(x,i) for x in xs]
    quiet=star+[(2,1),(1,0),(0,1)]
    tail=loop(xs,i,[0,1,5,7],6)
    early=tail+[(4,6)]
    pair=tail+[(2,0),(4,0)]
    cases=[(xs,g,t,i,k) for g in [quiet,tail,early,pair] for k in [5,6]]
    results=batch(where,cases)
    assert [r[0] for r in results]==[True,True,True,False,False,False,False,False]
    print("quiet cycle, long return, another short crossing and direct-pair failure")
