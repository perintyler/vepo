"""Check stronger identification, weaker class agreement, and an unprotected control."""
from historyviewprotected_controls import execute
from historyviewsample_represent_control import literal_eval,keys3,adequate,intro,subsets,product,coarsens


def protected(f,g,m):
    return all((f[i]==f[j])==(g[i]==g[j]) for i,j in product(range(len(f)),repeat=2)
               if (m>>i)&1)


def stable(f,g,m):
    xs=range(len(f))
    return not m or (coarsens(xs,f,g) and (coarsens(xs,g,f) or
                    len({g[i] for i in xs if m>>i&1})<=1))


def run(where,build=False):
    cases=[([0,0,1,1],[0,0,1,2],1),([0,0,1,1],[0,1,1,1],1),
           ([0,0,1,2],[0,0,1,1],1)]
    assert [protected(*c) for c in cases]==[True,False,True]
    code=intro+f"""def configs : List (List Nat × List Nat × Nat) := {cases}
#eval do
  for (f,g,m) in configs do
    IO.println (shortest [0,1,2,3] (Nat.testBit m) (item f) (item g)).length
"""
    assert list(map(int,execute(where,code)))==[3,2,1]
    print("Aliased permitted input, overhead two or zero when protected, one when split")
