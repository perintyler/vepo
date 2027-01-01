"""Read the distinguishing raw words in Lean and enumerate parent lists."""
from ast import literal_eval
from historybranchbias_controls import execute
from historybranches_structure_control import branches,families,product,distances
from historyboth_entry_control import view


def choices(n):
    return [[j for j in range(n+2) if m>>j&1] for m in range(2**(n+2))]


def favors(p):
    return 1 in p and 0 not in p and any(x>=2 for x in p)


def append(n,g,p):
    return g+[(n+2,x) for x in p]


def run(where,build=False):
    code="""#eval do
  for n in [:12] do
    for q in List.finRange n do
      IO.println (query q (n+7))
"""
    assert list(map(literal_eval,execute(where,code)))==[
        [i,0,n+7,n+7] for n in range(12) for i in range(2,n+2)]
    assert not favors([]) and not favors([0,1,2])
    assert favors([1,1,2]) and favors([2,1,2])
    print("66 raw words and duplicate parents")
