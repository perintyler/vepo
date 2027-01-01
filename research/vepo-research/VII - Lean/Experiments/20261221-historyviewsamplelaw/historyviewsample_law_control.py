"""Check the coverage rule with all catalogs, map pairs and hit sets on three inputs."""
from historyviewsample_represent_control import (
    execute,literal_eval,intro,product,subsets,full,keys3,adequate,probes)


def check(where,keys,lists,masks):
    n=len(keys[0])
    tests=probes(n)
    code=intro+f"""def classes : List (List Nat) := {keys}
def catalogs : List (List Nat) := {lists}
def masks : List Nat := {masks}
def tests : List (List Nat × List Nat) := {tests}
#eval do
  for f in classes do
    for g in classes do
      for m in masks do
        for xs in catalogs do
          IO.println (tests.map fun (c,d) => ((probe xs f g c d m).head?==some 0).toNat)
"""
    rows=iter(map(literal_eval,execute(where,code)))
    count=0
    valid=0
    for f,g,m in product(keys,keys,masks):
        expected=[full(f,g,c,d,m) for c,d in tests]
        for xs in lists:
            sample=next(rows)
            assert (sample==expected)==adequate(xs,f,g,m)
            valid+=sample==expected
            count+=1
    assert next(rows,None) is None
    print(valid,"adequate out of",count,"choices under",len(tests),"probes")


def run(where,build=False):
    check(where,keys3,subsets(3),list(range(8)))
