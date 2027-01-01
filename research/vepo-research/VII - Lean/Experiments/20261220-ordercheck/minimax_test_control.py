"""Compare analytic and search budgets on shared rank layouts."""
from ast import literal_eval
from minimax_controls import execute
from ranked_fixed_control import layouts
from ranked_depth_control import minimum


def bins(ids,xs):
    thresholds=sorted(set(ids))
    return [sum(sum(t<=x for t in thresholds)==i for x in xs)
            for i in range(1+len(thresholds))]


def run(where,build=False):
    cases=list(layouts())+[([1,3,1],[4,0,2]),([1,3],[]),([3,1],[2]),
        ([1,4],[0,2,3,5]),([2,4],[0,1,3,5])]
    src="""def rowText (ids xs : Word) : IO Unit := do
  let totals := (List.range 4).map (trials ids xs)
  let checks := (List.range 5).map fun k => (can ids k xs).toNat
  IO.println (counts ids xs,totals,checks)
#eval do
"""
    src+="".join(f"  rowText {ids} {xs[::-1]}\n" for ids,xs in cases)
    src+="""example : trials [1,3] [0,0] 0 = 1 := by decide +kernel
example : trials [1,3] [0] 0 = 0 := by decide +kernel
"""
    out=execute(where,src)
    for line,(ids,xs) in zip(out,cases,strict=True):
        counts,(totals,checks)=literal_eval(line)
        expected=minimum(ids,xs)
        assert counts==bins(ids,xs)
        assert totals==[expected+e if expected else 0 for e in range(4)]
        assert checks==[int(k>=expected) for k in range(5)]
    print(len(cases),"layouts, reversed, duplicate visible ranks, duplicate candidate overcount")
