"""Audit each deletion query and the exact retained order."""
from ast import literal_eval
from itertools import product
from historyviewcore_controls import execute


def good(xs):
    return 2 not in xs and not {0,1}.issubset(xs)


def allrows(where):
    xs=[list(v) for n in range(5) for v in product(range(3),repeat=n)]
    code=f"""def inputsC : List (List Nat) := {xs}
def okC (xs : List Nat) := !(xs.contains 2 || (xs.contains 0 && xs.contains 1))
#eval do
  for x in inputsC do
    IO.println (ViewCore.calls okC [] x)
    IO.println (ViewCore.trim okC [] x)
"""
    rows=iter(map(literal_eval,execute(where,code)))
    for x in xs:
        yield x,next(rows),next(rows)
    assert next(rows,None) is None


def run(where,build=False):
    n=0
    for x,probes,result in allrows(where):
        acc=[]
        assert len(probes)==len(x)
        for i,probe in enumerate(probes):
            assert probe==acc+x[i+1:]
            if good(probe):
                acc.append(x[i])
            n+=1
        assert acc==result
    print(n,"logical trim probes")
