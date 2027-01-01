"""Check opposing feasibility and support trends with a two-key choice."""
from ast import literal_eval
from historyviewinterval_controls import execute


def family(a=0,b=1):
    return f"""def keyLeft : Event Nat Unit := (.ok {a},false)
def keyRight : Event Nat Unit := (.ok {b},false)
def waitFor : Event Nat Unit := (.error (),false)
def goalA : Event Nat Unit := (.ok {a},true)
def goalB : Event Nat Unit := (.ok {b},true)
def turn (k : Nat) (x : Event Nat Unit) :=
  [keyLeft,keyRight] ++ List.replicate k waitFor ++ [x]
def baseT (k : Nat) := [turn k goalA,turn k goalB]
def moreT (k : Nat) := [turn k goalA ++ [keyRight]]
"""


def trend(where,a,b):
    code=family(a,b)+"""#eval do
  for k in [:4] do
    for d in [:7] do
      let z := Compile.test (baseT k) (observe id d) id SingletonTrace.enough
      IO.println [z.toNat,(marks (baseT k) (moreT k) id d).toNat]
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert rows==[[int(a==b or d>k),int(d<=1)] for k in range(4) for d in range(7)]
    return len(rows)


def run(where,build=False):
    print(trend(where,0,1)+trend(where,0,0),"opposing trends including aliased keys")
