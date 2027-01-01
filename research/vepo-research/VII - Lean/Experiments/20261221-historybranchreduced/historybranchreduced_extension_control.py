"""Use the identical two new vertices across all leaves."""
from historybranches_structure_control import families,literal_eval,distances
from historybranchreduced_controls import execute


def extend(n,g):
    return g+[(n+2,0),(n+3,n+2),(n+3,1)]


def run(where,build=False):
    code="""#eval do
  for n in [:20] do
    IO.println ((attach n).parents (n+2) ++ (attach n).parents (n+3))
    for q in List.finRange n do
      IO.println (pairWord q)
"""
    rows=iter(map(literal_eval,execute(where,code)))
    for n in range(20):
        assert next(rows)==[0,n+2,1]
        for i in range(2,n+2):
            assert next(rows)==[i,n+3]
    assert not list(rows)
    print("20 extensions and 190 pair words")
