"""Use at most one additional distinct upper tip for any length."""
from forkpareto_controls import execute
from forkexit_family_control import parse,observe,outcome


pre="""def readPareto (ids : Word) (g : Edges) (t i h : Nat) : IO Unit := do
  let p := ForkPareto.plan ids t i h (2*ids.length+1)
  IO.println p.inputs
  IO.println p.rows
  IO.println (ForkLadder.report (ForkSlots.trim g t) p)
  IO.println (ForkPareto.run ids t i h (2*ids.length+1) p.inputs.length g)
"""


def batch(where,cases):
    src=pre+"#eval do\n"
    for ids,g,t,i,h in cases:
        src+=f"  readPareto {ids} {g} {t} {i} {h}\n"
    lines=iter(execute(where,src))
    answers=[]
    for ids,g,t,i,h in cases:
        w,rows=parse(next(lines)),parse(next(lines))
        n=len(ids)
        c=h
        m=max(n,c-int(max(ids)<i))
        assert len(w)==n+m and len(rows)==2+2*n+3*m
        ext=[(x,y) for x,ps in rows for y in ps]
        es=[(x,y) for x,y in g if max(x,y)<t]+ext
        mx,a,b=observe(es,w)
        assert mx==list(dict.fromkeys(w))[n:]
        assert len(set(w))==2*n+int(m>n) and len(dict(rows))==len(rows)
        if m>n:
            assert w[2*n:]==[mx[-1]]*(m-n)
        assert next(lines)==f"(some ({mx}, ({outcome(a)}, {outcome(b)})))"
        ok=next(lines)
        assert ok in ['(some true)','(some false)']
        ok=ok=='(some true)'
        assert ok==(a[1]==b[1]==i)
        print(ids,t,i,h,len(w),a,b,ok)
        answers.append((ok,ext,w,mx))
    assert not list(lines)
    return answers


def run(where,build=False):
    cases=[]
    for xs,i in [([4,2,6],3),([2,4,6],7)]:
        for k in [3,4,6]:
            cases.append((xs,[(x,i) for x in xs],9,i,k))
    assert all(v[0] for v in batch(where,cases))
    print(len(cases),"cases with no padding, a singleton and repeated padding")
