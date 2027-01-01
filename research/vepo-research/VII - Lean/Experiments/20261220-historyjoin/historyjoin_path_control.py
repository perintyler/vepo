"""Compare union and staged path lengths, including non-shortest routes."""
from ast import literal_eval
from historyjoin_controls import execute
from historyschedule_order_control import valid


pre="""open HistoryCaps HistoryShape
def stages (w v fs ds : Word) (B k : Nat) : IO Unit := do
  let f := fun i => fs[i]?.getD 0
  let d := fun i => ds[i]?.getD 0
  let a := v.headD 0
  let e := wire v v B k a f d
  let ns := List.range' B (2*k+1) ++ v.eraseDups.map (tip B k)
  let K := B+2*k+2+v.sum
  let u := HistoryLine.line w v K a (tip B k)
  IO.println (HistorySchedule.rows e ns)
  IO.println (HistorySchedule.rows u (HistoryLine.ids w v K))
  IO.println (w.map (tip K 0))
  IO.println (v.map (tip K 0))
"""


def emit(where,cases):
    code=pre+"#eval do\n"+"".join(f"  stages {w} {v} {f} {d} {b} {k}\n"
                                    for w,v,f,d,b,k in cases)
    lines=iter(map(literal_eval,execute(where,code)))
    for w,v,f,d,b,k in cases:
        first,second,q,r=[next(lines) for _ in range(4)]
        assert valid(list(set(f)),first+second)
        assert max(len(p) for _,p in first)==2 and all(len(p)==1 for _,p in second)
        assert len(second)==len(set(w))
        yield first,second,q,r
    assert not list(lines)


def edges(rows):
    return [(x,p) for x,ps in rows for p in ps]


def paths(g,x):
    return {(x,0)}|{(c,n+1) for i,p in g if x==i for c,n in paths(g,p)}


def run(where,build=False):
    g=[(0,1),(0,2),(1,2)]
    case=([2,1,0,2,3],[1,3],[0,0,0,1],[0,2,0,1],10,3)
    first,second,q,r=next(emit(where,[case]))
    assert not valid([0,1],first+[(first[0][0],[])]+second)
    a=g+edges(first)
    result={x:paths(a,x) for x in [0,1]+list(dict(first))}
    for x,[p] in second:
        result[x]={(x,0)}|{(c,n+1) for c,n in result[p]}
    assert all(paths(a+edges(second),x)==p for x,p in result.items())
    assert {n for c,n in result[r[0]] if c==2}=={5,6}
    print(len(result),"labels, nonminimal lengths retained, duplicate rejected")
