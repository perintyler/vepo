"""Validate positive and negative answers on deliberately incomplete catalogs."""
from ast import literal_eval
from itertools import product
from historyviewdiagnose_controls import execute

intro="""def item (l : List Nat) (i : Nat) := l[i]?.getD 0
def limitOf (c : List Nat) : Cap Nat := ⟨item c 0,item c 1,fun i => item c (i+2)⟩
def printResult : Option (Failure Nat) → List Nat
  | none => [0]
  | some (.split a i j) => [1,a,i,j]
  | some (.load l) => 2::l
  | some (.merge i j l) => 3::i::j::l
def probe (xs f g c d : List Nat) (m : Nat) :=
  printResult (scan xs (Nat.testBit m) (item f) (limitOf c) (item g) (limitOf d))
"""


def fit(k,c,l):
    keys={k[i] for i in l}
    return len(keys)<=c[0] and sum(c[2+j] for j in keys)<=c[1]


def validate(r,xs,f,g,c,d,m):
    if not r[0]:
        assert r==[0]
        return
    assert all(x in xs for x in r[1:])
    if r[0]==1:
        _,a,i,j=r
        assert m>>a&1 and fit(f,c,[a]) and f[i]==f[j] and g[i]!=g[j]
        return
    if r[0]==2:
        l=r[1:]
        assert fit(f,c,l) and len(l)<=min(c[0],d[0]+1)
    else:
        assert r[0]==3
        _,i,j,*l=r
        assert g[i]==g[j] and f[i]!=f[j] and all(fit(f,c,[a]) for a in l)
    assert all(m>>a&1 for a in l) and not fit(g,d,l)
    assert len(l)==len({g[a] for a in l})


def run(where,build=False):
    code=intro+"""#eval do
  for xs in [[],[0],[1],[0,1],[1,0,1]] do
    IO.println (probe xs [0,0] [0,1] [1,1,1] [1,1,1,1] 1)
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert [r[0] for r in rows]==[0,0,0,1,1]
    for r,xs in zip(rows,[[],[0],[1],[0,1],[1,0,1]]):
        validate(r,xs,[0,0],[0,1],[1,1,1],[1,1,1,1],1)
    print("Even full active-key coverage can miss a split outside the hit domain")
