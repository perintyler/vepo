"""Check minimum size against all subsets of each small adequate reference."""
from historyviewminimum_controls import execute
from historyviewsample_represent_control import literal_eval,keys3,adequate,intro,product
from itertools import combinations


def check(where,cases):
    assert all(adequate(ys,f,g,m) for ys,f,g,m in cases)
    code=intro+f"""def inputs : List (List Nat × List Nat × List Nat × Nat) := {cases}
#eval do
  for (ys,f,g,m) in inputs do
    let t := Nat.testBit m
    IO.println (basis ys t (item f),shortest ys t (item f) (item g))
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert len(rows)==len(cases)
    overhead=[0]*3
    for (bs,out),(ys,f,g,m) in zip(rows,cases):
        assert set(out)<=set(ys) and adequate(out,f,g,m)
        assert len(bs)==len({f[i] for i in range(len(f)) if (m>>i)&1})
        assert len(bs)<=len(out)<=len(bs)+2
        size=next(d for d in range(len(ys)+1)
                  if any(adequate(t,f,g,m) for t in combinations(ys,d)))
        assert len(out)==size
        overhead[len(out)-len(bs)]+=1
    print(len(rows),"minimum checks, overhead zero through two",overhead)
    return [len(r[1]) for r in rows]


def run(where,build=False):
    check(where,[([2,1,0,1],k,k,t) for k,t in product(keys3,range(8))])
