"""Force every distinct key at one cut and compare two weight systems."""
from ast import literal_eval
from itertools import product
from historyviewbundle_controls import execute


def subsets(n):
    return [[i for i in range(n) if (mask>>i)&1] for mask in range(2**n)]


def decisions(where,keys,limits,ls,probe=False):
    code=f"""def allKeys : List (List Nat) := {keys}
def allCaps : List (List Nat) := {limits}
def allLists : List (List Nat) := {ls}
def nKey (k : List Nat) (i : Nat) := k[i]?.getD 0
def setCap (s : List Nat) : Cap Nat :=
  ⟨nKey s 0,nKey s 1,fun i => nKey s (i+2)⟩
#eval do
  for k in allKeys do
    for s in allCaps do
      for l in allLists do
        let f := nKey k
        let c := setCap s
        let w := requests Unit false l
        let us := l.map fun i => w++[ask Unit i]
        let fixed := Compile.test (w::us) (fun q _ => q.length) f c
"""
    if probe:
        code+="""        IO.println [fixed.toNat,(ViewInterval.accepts [w] us f w c 0).toNat,
          (ViewFirst.testAny [w] us f w c).toNat,(ViewInterval.accepts [w] us f w c 1).toNat]
"""
    else:
        code+="""        IO.println [fixed.toNat]
"""
    rows=list(map(literal_eval,execute(where,code)))
    expected=[]
    for k,c,l in product(keys,limits,ls):
        need={k[i] for i in l}
        fit=len(need)<=c[0] and sum(c[2+j] for j in need)<=c[1]
        expected.append([fit]*3+[not l] if probe else [fit])
    assert rows==expected,[(i,r,e) for i,(r,e) in enumerate(zip(rows,expected)) if r!=e][:8]
    return [bool(row[0]) for row in rows]


def run(where,build=False):
    rows=decisions(where,[[0,1,2],[0,1,1],[0,0,0]],[[2,3,1,2,3],[1,5,1,2,3],[2,1,0,0,2]],
                   subsets(3)+[[2,0,2],[2,2,2]])
    print(len(rows),"fixed length-label tests with alias and weight controls")
