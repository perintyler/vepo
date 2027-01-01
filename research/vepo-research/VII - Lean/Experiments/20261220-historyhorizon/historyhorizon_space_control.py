"""Count fitting injective names directly for small visible and fresh sets."""
from itertools import permutations,product
from historyhorizon_controls import execute


def run(where,build=False):
    words=[[],[8],[6,6],[8,7,8],[1,2,8,2],[2,0,4,9],[1,2,3,5,7]]
    cases=list(product(range(4),range(4),words))
    src=f"""def words : List Word := {words}
#eval do
  for k in List.range 4 do
    for d in List.range 4 do
      for w in words do
        IO.println (decide (HistoryWidth.width w ≤ d+k))"""
    rows=execute(where,src)
    empty=0
    for (k,d,w),row in zip(cases,rows,strict=True):
        fits=next(permutations(range(k+d),len(set(w))),None) is not None
        assert (row=="true")==fits
        empty+=int(not fits)
    print(len(rows),"name availability checks,",empty,"vacuous")
