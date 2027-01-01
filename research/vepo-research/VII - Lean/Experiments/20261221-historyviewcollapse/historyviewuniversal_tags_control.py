"""A finite implementation of equal-length prefix tags, compared to a direct model."""
from ast import literal_eval
from itertools import product
from historyviewuniversal_controls import execute

keys3=[[0,0,0],[0,0,1],[0,1,0],[0,1,1],[0,1,2]]
intro="""def getNat (l : List Nat) (i : Nat) := l[i]?.getD 0
def coded (i j : Nat) (l : List Nat) (a : Nat) :=
  requests Unit false ((l.map fun b => if b==a then i else j)++l)
def capacity (c : List Nat) : Cap Nat :=
  ⟨getNat c 0,getNat c 1,fun i => getNat c (i+2)⟩
"""


def trials(where,cases):
    code=intro+f"""def samples : List (List Nat × List Nat × Nat × Nat × List Nat) := {cases}
#eval do
  for (k,c,i,j,l) in samples do
    let f := getNat k
    let t := coded i j l i
    let ts := t::l.map (coded i j l)
    let us := l.map fun x => coded i j l x++[ask Unit x]
    IO.println [(ViewInterval.accepts ts us f t (capacity c) 0).toNat,
      (ViewFirst.testAny ts us f t (capacity c)).toNat]
"""
    rows=list(map(literal_eval,execute(where,code)))
    expected=[]
    for k,c,i,j,l in cases:
        need=[{k[a] for a in l}] if k[i]==k[j] else [{k[a]} for a in l]
        expected.append([all(len(s)<=c[0] and sum(c[2+a] for a in s)<=c[1] for s in need)]*2)
    assert rows==expected
    return [bool(r[0]) for r in rows]


def run(where,build=False):
    code=intro+f"""def catalog : List (List Nat) := {keys3}
#eval do
  for k in catalog do
    for i in [:3] do
      for j in [:3] do
        for a in [:3] do
          let t := coded i j [0,1,2] a
          IO.println ((Residence.used t).map (getNat k))
"""
    rows=list(map(literal_eval,execute(where,code)))
    expected=[[k[i if a==b else j] for b in range(3)]+k for k in keys3
              for i,j,a in product(range(3),repeat=3)]
    assert rows==expected
    print(len(rows),"encoded tag and acquisition words")
