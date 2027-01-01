"""Obtain both concrete DAGs and compare the changed row of the distance table."""
from ast import literal_eval
from historydag_controls import execute
from walk_local_control import distances
from range_order_control import answer


def emit(where,cases):
    src="""def out (w : Word) (a : Nat) : IO Unit := do
  IO.println [source w a,center w,cap w,levels w,ceiling w]
  IO.println (emit w a true)
  IO.println (emit w a false)
#eval do
"""
    lines=iter(map(literal_eval,execute(where,src+"".join(f"  out {w} {a}\n" for w,a in cases))))
    for w,a in cases:
        assert a in w and len(set(w))>=2
        s,c,b,l,t=next(lines)
        hi,lo=next(lines),next(lines)
        assert l==2*len(w)+1 and s==a+len(w)*b and t==b*(1+l)
        assert s>=b>c>max(w) and all(max(e)<t for e in hi+lo)
        assert set(lo)<set(hi) and set(hi)-set(lo)=={(s,c)}
        yield hi,lo,s,c,b,l


def run(where,build=False):
    cases=[(w,a) for w in [[1,0],[1,0,0],[2,0,2,3]] for a in sorted(set(w))]
    for (w,a),(hi,lo,s,c,b,l) in zip(cases,emit(where,cases),strict=True):
        for x in set(w):
            full=distances(hi,x)
            reduced=distances(lo,x)
            assert full[c]==len(w)+1
            assert reduced=={y:n for y,n in full.items() if x!=a or y!=c}
        assert answer(hi,w)==(len(w)*(len(w)+1),c)
        assert answer(lo,w)[0]==answer(hi,w)[0] and answer(lo,w)[1]>c
    print(len(cases),"one-cell changes with target tie and different winner IDs")
