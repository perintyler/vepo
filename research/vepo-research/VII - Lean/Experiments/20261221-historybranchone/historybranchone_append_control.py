"""Check the common appended vertex and read words."""
from historybranches_structure_control import families,literal_eval
from historybranchone_controls import execute


def appended(n,g):
    assert n>0
    return g+[(n+2,2),(n+2,1)]


def run(where,build=False):
    code="""#eval do
  for n in [:19] do
    for q in List.finRange n do
      IO.println ((add n).parents (n+2) ++ readWord q)
"""
    assert list(map(literal_eval,execute(where,code)))==[
        [2,1,i,0,n+2,n+2] for n in range(19) for i in range(2,n+2)]
    print("171 shared extension words")
