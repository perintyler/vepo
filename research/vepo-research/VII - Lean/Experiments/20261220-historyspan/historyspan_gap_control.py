"""Weighted offsets use one control per symbol. Totals need not be dense."""
from itertools import product
from historyspan_controls import execute


def run(where,build=False):
    words=[[0,1],[0,0,1],[0,0,1,1],[0,0,0,1,1],[1,0,1,2]]
    src=f"""def words : List Word := {words}
#eval do
  for w in words do
    for k in List.range 4 do
      for a in List.range 5 do
        for b in List.range 5 do
          IO.println (HistoryCaps.total k (fun x => if x=0 then a else b) w)"""
    lines=execute(where,src)
    for line,(w,k,a,b) in zip(lines,product(words,range(4),range(5),range(5)),strict=True):
        assert int(line)==sum(min(k,b if x else a) for x in w)
    def sums(w,k):
        return {sum(d[x] for x in w) for d in product(range(k+1),repeat=len(set(w)))}
    assert sums(words[2],1)=={0,2,4}
    assert sums(words[3],1)=={0,2,3,5}
    assert 2 in sums(words[0],1)
    print(len(lines),"clipped totals and two gapped offset sets")
