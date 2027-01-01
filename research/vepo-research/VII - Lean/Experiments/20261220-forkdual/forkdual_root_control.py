"""Independently score the raw and surviving words on printed rows."""
from forkdual_controls import execute
from forkpool_fan_control import parse,score
from range_sheet_control import distances
from range_order_control import answer
from forkpool_pair_control import member

pre="""def oneCall (ids : Word) (es : Edges) (t i k : Nat) : IO Unit := do
  let p := ForkDual.packet ids t i k
  IO.println p.rows
  IO.println p.inputs
  IO.println (ForkDual.report es p)
  IO.println (ForkDual.accept es p)
"""


def call(ids,es,t,i,k):
    return f"  oneCall {ids} {es} {t} {i} {k}\n"


def outcome(r):
    return "none" if r is None else f"(some ({r[1]}, {r[0]}))"


def check(lines,ids,g,t,i,k):
    rows,raw=map(parse,[next(lines),next(lines)])
    n=len(ids)
    l=max(n,k)
    assert len(rows)==len(set(x for x,_ in rows))==1+2*n+l
    assert len(set(raw))==len(raw)==n+l
    ext=[(x,y) for x,ps in rows for y in ps]
    assert len(ext)==3*n+n*(l-1)
    es=g+ext
    ds={x:distances(es,x) for x in raw}
    mx=[y for y in raw if all(y==x or y not in ds[x] for x in raw)]
    assert mx==raw[n:]
    for x,ps in rows:
        assert len(ps)==len(set(ps))
        for y in ps:
            assert x not in distances(es,y)
            assert all(y==z or z not in distances(es,y) for z in ps)
    assert score(g,rows,raw)[t]==2*n+3*l
    assert score(g,rows,mx)[t]==3*l
    a,b=answer(es,raw),answer(es,mx)
    line=next(lines)
    assert line==f"(some ({mx}, ({outcome(a)}, {outcome(b)})))",line
    ok=parse(next(lines))
    assert ok==(a[1]==b[1]==i)
    print(ids,t,i,k,mx,a,b,ok,member(ids,g,i))
    return a,b,ok

def run(where,build=False):
    ids=[2,3,4]
    g=[(x,1) for x in ids]
    cases=[(ids,es,6,1,3) for es in [g,[],g[:2],g+[(2,0),(3,0)],g+[(2,5),(5,4)]]]
    lines=iter(execute(where,pre+"#eval do\n"+"".join(call(*p) for p in cases)))
    assert [check(lines,*p)[2] for p in cases]==[True]+[False]*4
    assert not list(lines)
