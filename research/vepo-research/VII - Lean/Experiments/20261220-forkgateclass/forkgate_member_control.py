"""Recompute cumulative answers and actual consumption from printed packets."""
from ast import literal_eval
from forkgate_controls import execute
from forkgate_sparse_control import score, unpack
from range_order_control import answer

pre="""def inspectPackets (ids : Word) (i h B : Nat) (g : Edges) (r : Bool) : IO Unit := do
  let ws := ForkLoss.queries ids i h
  let t := KeepTrial.startAt g B
  let ps := packets r i t ws
  IO.println ws
  IO.println t
  IO.println (count ps)
  IO.println (probeAll r ids t i h g)
  IO.println (ForkGate.trace g ps)
  for p in ps do
    IO.println p.rows
    IO.println p.inputs
"""


def call(ids,i,h,b,g,r):
    return f"  inspectPackets {ids} {i} {h} {b} {g} {str(r).lower()}\n"


def check(lines,ids,i,h,b,g,r):
    ws=literal_eval(next(lines))
    t=int(next(lines))
    measured=literal_eval(next(lines))
    result=next(lines)
    bits=literal_eval(next(lines).title())
    total=0
    rows_used=0
    assert t>max([b]+[x for edge in g for x in edge])
    es=g[:]
    for w,bit in zip(ws,bits,strict=True):
        rows,tips=unpack([next(lines),next(lines)])
        assert [x for x,_ in rows]==list(range(t,t+len(rows)))
        values=score(es,rows,tips)
        assert bit==(min(values,key=lambda x:(values[x],x))==i)==(answer(g,w)==(len(w),i))
        assert len(rows)==(2*len(w)+4 if r else len(w)+3)
        t+=len(rows)
        rows_used+=len(rows)
        es.extend((x,y) for x,ps in rows for y in ps)
        total+=4*len(w)+3 if r else 2*len(w)+2
    assert measured==(rows_used,total) and total==len(es)-len(g)
    assert result==str(all(bits)).lower()
    print(ws,measured,bits)
    return all(bits)


def run(where,build=False):
    a=[(1,0),(2,0)]
    b=a+[(1,3),(3,2)]
    cases=[([1,2],0,h,3,g,r) for h,g in [(1,a),(2,b),(1,b),(2,[]),
            (2,[(1,0),(2,3),(3,0)]),(2,a+[(0,91)])] for r in (False,True)]
    cases.extend([([1,2,5],3,2,6,[(1,3),(2,3),(5,3)],r) for r in (False,True)])
    lines=iter(execute(where,pre+"#eval do\n"+"".join(call(*p) for p in cases)))
    assert [check(lines,*p) for p in cases]==[b for v in [1,0,1,0,0,1,1] for b in [bool(v)]*2]
    assert not list(lines)
    print("14 cumulative traces, hidden rank above B allowed, understated h misses the crossing")
