"""Check the concrete word, rank tags, row layout and both returned comparisons."""
from forkladder_controls import execute
from forkexit_family_control import parse,observe,outcome
from forkdual_root_control import member


pre="""def testLadder (ids : Word) (es : Edges) (t i h : Nat) : IO Unit := do
  let p := ForkLadder.packet ids t i h
  IO.println p.rows
  IO.println p.inputs
  IO.println (ForkLadder.report es p)
  IO.println (ForkLadder.accept es p)
"""


def call(xs,g,t,i,h):
    return f"  testLadder {xs} {g} {t} {i} {h}\n"


def read(lines,xs,g,t,i,h):
    rows,raw=map(parse,[next(lines),next(lines)])
    n=len(xs)
    m=max(n,h-int(max(xs)<i))
    tags=xs+list(range(t,t+m-n))
    a=[t+2+5*x for x in xs]
    u=[t+5+5*x for x in tags]
    assert raw==a+u and len(set(raw))==n+m
    assert len(rows)==len(dict(rows))==2+2*n+3*m
    r=dict(rows)
    assert r[t]==[]
    for x,v in zip(xs,a,strict=True):
        assert r[v]==[x,v-1]
        assert r[v-1]==[t]+[z for z in xs if x!=z]
    assert r[t+3]==a
    for k in range(m):
        assert r[t+8+5*k]==[t+3+5*k]
    for x,v in zip(tags,u,strict=True):
        assert r[v]==[v-1]+[z for z in xs if x!=z]
        assert r[v-1]==[t,t+3+5*m]
    seen=set(xs)
    for x,ps in rows:
        assert x>=t and x not in seen and set(ps)<=seen and len(set(ps))==len(ps)
        seen.add(x)
    ext=[(x,y) for x,ps in rows for y in ps]
    full=g+ext
    mx,f,b=observe(full,raw)
    assert mx==u
    line=next(lines)
    assert line==f"(some ({mx}, ({outcome(f)}, {outcome(b)})))",line
    yes=parse(next(lines))
    assert yes==(f[1]==b[1]==i)
    print(xs,t,i,h,len(rows),len(ext),len(raw),mx,f,b,yes)
    return yes,full,raw,(mx,f,b)


def batch(where,cases):
    lines=iter(execute(where,pre+"#eval do\n"+"".join(call(*v) for v in cases)))
    result=[read(lines,*v) for v in cases]
    assert not list(lines)
    return result


def run(where,build=False):
    cases=[]
    for xs,i in [([2,3],1),([4,2,3],1),([4,2,3],5),([4,2,3,6],5)]:
        for h in [1,5]:
            cases.append((xs,[(x,i) for x in xs],7,i,h))
    assert all(p[0] for p in batch(where,cases))
