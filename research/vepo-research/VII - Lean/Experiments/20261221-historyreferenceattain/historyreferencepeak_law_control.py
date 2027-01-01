"""Check attainment, including small n and a second candidate."""
from ast import literal_eval
from historyreferencepeak_controls import execute


def run(where,build=False):
    rows=execute(where,"""#eval do
  for n in [:65] do
    let F := fun i => n-i
    let P := HistoryPeak.hint F F n
    let R := fun x => if F x+4=n then some (F (n-2)) else none
    IO.println (HistoryPeak.limit n,(HistoryReference.certificate F P n).length,
      (HistoryReference.certificate F R n).length)
""")
    for n,line in zip(range(65),rows,strict=True):
        lim,(first,second)=literal_eval(line)
        assert first==lim==(max(n-2,0) if n<4 else (n-1)**2//4+1)
        if n>=5:
            assert second==lim
        if n==4:
            assert second<lim
    print(len(rows),"sizes, second witness succeeds from five")
