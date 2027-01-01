"""Read emitted packets back and rescore both execution branches."""
from forkone_controls import execute
from forkpool_fan_control import parse, score
from forkpool_pair_control import member

pre="""def runPlan (ids : Word) (g : Edges) (T i h : Nat) (cy : Bool) : IO Unit := do
  let ps := program ids i h T cy
  IO.println (ForkOne.price ids i h)
  IO.println (ForkGate.trace g ps)
  for p in ps do
    IO.println p.rows
    IO.println p.inputs
"""


def call(ids,g,t,i,h,cy):
    return f"  runPlan {ids} {g} {t} {i} {h} {str(cy).lower()}\n"


def check(lines,ids,g,t,i,h,cy):
    n=len(ids)
    k=h+cy
    l=max(n,k)
    count=int(next(lines))
    bits=parse(next(lines))
    assert len(bits)==count==1+int(n>=3 and h>=2 and any(x not in ids for x in range(i)))
    dims=[(n+3,2*n+2),(max(n,k+1),n*(max(n,k+1)-1))] if count==2 else [
          (n+l+4,2+3*n+l+n*l)]
    es=g[:]
    for bit,(r,e) in zip(bits,dims,strict=True):
        rows,tips=parse(next(lines)),parse(next(lines))
        assert len(rows)==len(set(x for x,_ in rows))==r
        assert sum(len(ps) for _,ps in rows)==e
        assert len(tips)==len(set(tips)) and set(tips)<=set(x for x,_ in rows)
        assert min(x for x,_ in rows)>=t
        s=score(es,rows,tips)
        assert bit==(min(s,key=lambda x:(s[x],x),default=None)==i)
        es.extend((x,y) for x,ps in rows for y in ps)
    print(ids,i,h,cy,bits,member(ids,g,i))
    return all(bits)


def run(where,build=False):
    cases=[(v,[(a,i) for a in v],10,i,h,c) for v,i,h in [
        ([1,2],0,1),([0,1,3],2,2),([2,3,4],1,1),([2,3,4],1,2),([2,3],1,5)]
        for c in (False,True)]
    lines=iter(execute(where,pre+"#eval do\n"+"".join(call(*p) for p in cases)))
    assert all(check(lines,*p) for p in cases) and not list(lines)
    print("10 matching executions, both plans, exact rows and edges")
