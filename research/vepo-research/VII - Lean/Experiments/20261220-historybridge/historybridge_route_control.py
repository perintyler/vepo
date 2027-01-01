"""Decode emitted bridges and check failures of two nearby alternatives."""
from ast import literal_eval
from historybridge_controls import execute
from walk_local_control import distances
from range_order_control import answer


def graphs(where,cases):
    code="""def out (w : Word) (a b : Nat) : IO Unit := do
  IO.println [CoverDAG.source w b,HistoryCover.center w,CoverDAG.cap w,HistoryDirect.toll w,ceiling w]
  IO.println (emit w a b true)
  IO.println (emit w a b false)
#eval do
"""
    it=iter(map(literal_eval,execute(where,code+"".join(f"  out {w} {a} {b}\n" for w,a,b in cases))))
    for w,a,b in cases:
        assert a!=b and a in w and b in w
        s,c,d,l,t=next(it)
        hi,lo=next(it),next(it)
        assert l==len(w)*(len(w)+1)+1 and s==b+len(w)*d and t==d*(1+l)
        assert s>=d>c>max(w) and all(max(e)<t for e in hi+lo)
        assert set(lo)<set(hi) and set(hi)-set(lo)=={(s,c)}
        yield hi,lo,s,c,d,l,t
    assert not list(it)


def run(where,build=False):
    w=[0,1]
    (hi,lo,s,c,d,l,t),=graphs(where,[(w,0,1)])
    assert distances(hi,0)[1]==distances(lo,0)[1]==7
    assert answer(hi,w)==(6,c) and answer(lo,w)[1]!=c
    assert answer(hi+[(0,1)],w)==answer(lo+[(0,1)],w)==(1,1)
    wrong=[e for e in hi if e!=(s-1,c)]
    assert distances(wrong,0)[c]==l+3 and c not in distances(lo,1)
    print("one-step route masks the target, opposite deletion leaves a detour of",l+3)
