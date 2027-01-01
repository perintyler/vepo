"""Compare emitted walks with Python slicing of the corpus."""
from ast import literal_eval
from itertools import product
from historyobligationcompile_controls import execute


preamble="""abbrev Item := Nat × Nat
def readEvent (p : Item) : Event Nat Nat :=
  (if p.1<10 then .ok p.1 else .error (p.1-10),p.2==1)
def outEvent (p : Event Nat Nat) : Item :=
  (match p.1 with | .ok k => k | .error e => 10+e,p.2.toNat)
def tag (n : Nat) (q t : List (Event Nat Nat)) :=
  (q.length+2*t.length+((q.map outEvent).map Prod.fst).sum)%n
def pack (t : List (List Item)) := t.map (List.map readEvent)
def aliasKey (x : Nat) := x%2
"""


def display(ts):
    return str([list(t) for t in ts])


def extract(ts,n):
    def label(t,i):
        return (i+2*(len(t)-i)+sum(k for k,b in t[:i]))%n
    return [label(t,0) for t in ts],[(label(t,i),k%2 if k<10 else k,b,label(t,i+1))
            for t in ts for i,(k,b) in enumerate(t)]


def walks(where,cases):
    code=preamble+"""def walkOutput (n : Nat) (raw : List (List Item)) : IO Unit := do
  let ts := pack raw
  let g := graph ts (tag n) aliasKey
  let arcs := g.map fun a => (a.source,(outEvent a.event).1,(outEvent a.event).2,a.target)
  IO.println (initial ts (tag n),arcs)
#eval do
"""
    for ts,n in cases:
        code+=f"  walkOutput {n} {display(ts)}\n"
    for case,line in zip(cases,execute(where,code),strict=True):
        st,arcs=literal_eval(line)
        assert (st,[(s,k,b,t) for s,(k,(b,t)) in arcs])==extract(*case)


def run(where,build=False):
    alphabet=[(0,0),(2,1),(1,0),(10,0),(11,1)]
    ts=[t for i in range(4) for t in product(alphabet,repeat=i)]
    walks(where,[(ts[i:i+12],3) for i in range(0,len(ts),12)])
    print(len(ts),"ordered traces and",sum(map(len,ts)),"transitions")
