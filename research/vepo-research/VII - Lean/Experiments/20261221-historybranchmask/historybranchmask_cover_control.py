"""Enumerate short witnesses that hide one pair while separating all other pairs."""
from historybranchlocal_chain_control import product,combinations,required,joint,model
from historybranchmask_controls import execute
from ast import literal_eval


def candidates(n):
    words=set()
    for i,j,k in product(range(2,n+2),repeat=3):
        for leaves in [[i],[i,j],[i,i,j],[i,j,k,k],[i,i,j,k,k]]:
            for d in [1,2,4]:
                words.add(tuple(sorted(leaves)+[n+3]*d))
    return sorted(words,key=lambda w:(len(w),w))


def run(where,build=False):
    code="""#eval do
  for n in [:9] do
    IO.println ((cube n).map fun x => HistoryGroupPanel.pack x)
"""
    assert list(map(literal_eval,execute(where,code)))==[list(range(2**n)) for n in range(9)]
    print("nine complete Lean cubes")
