"""Exercise bisection, thirds and endpoint-aware clipping on every price pair."""
from ast import literal_eval
from historysplitpair_controls import execute


def runs(where):
    src="""#eval do
  for c in List.range' 1 10 do
    for w in [1,2] do
      let n := if w=1 then c else 2*c-1
      let k := ((List.range 6).find? fun k => n≤HistoryDifferent.limit k).getD 6
      for i in List.range' w n do
        for j in List.range' w n do
          let q := fun p : Nat × Nat => (HistoryPairRead.bit i p.1,HistoryPairRead.bit j p.2)
          let t := HistoryDifferent.strategy c k 0 1 w
          IO.println (c,w,i,j,k,(readout q t).toNat,trace q t)"""
    for c,(w,(i,(j,(k,(a,qs))))) in map(literal_eval,execute(where,src)):
        yield c,w,i,j,k,a,qs


def run(where,build=False):
    count=0
    uneven=0
    for c,w,i,j,k,a,qs in runs(where):
        count+=1
        assert a==int(i==j) and len(qs)<=k
        assert all(1<=x<=2*c+1 and 1<=y<=2*c+1 for x,y in qs)
        uneven+=int(any(x!=y for x,y in qs))
    assert count==sum(c*c+(2*c-1)**2 for c in range(1,11)) and uneven
    print(count,"crossed prices,",uneven,"paths with different chain lengths")
