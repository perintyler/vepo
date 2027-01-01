"""Cross-check the protected formula against every three-input subset."""
from historyviewprotected_pair_control import (
    execute,keys3,intro,adequate,product,subsets,protected,stable)


def run(where,build=False):
    count=0
    for f in keys3:
        cases=[(g,m) for g,m in product(keys3,range(8)) if protected(f,g,m)]
        code=intro+f"""def configs : List (List Nat × Nat) := {cases}
#eval do
  for (g,m) in configs do
    IO.println (shortest [0,1,2] (Nat.testBit m) (item {f}) (item g)).length
"""
        rows=list(map(int,execute(where,code)))
        assert len(rows)==len(cases)
        for (g,m),x in zip(cases,rows):
            base=len({f[i] for i in range(3) if m>>i&1})
            assert x==base+2*int(not stable(f,g,m))
            assert x==min(len(l) for l in subsets(3) if adequate(l,f,g,m))
        count+=len(rows)
    print(count,"protected three-input settings")
