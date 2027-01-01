"""Check all cut indices against direct prefix/preview pairs."""
from ast import literal_eval
from itertools import product
from historyviewindex_controls import execute


def views(t,d):
    return [(t[:i],t[i:i+d]) for i in range(len(t)+1)]


def small(a=0,b=1):
    keys=[a,b,None]
    events=list(product(keys,[False,True]))
    traces=[t for n in range(3) for t in product(events,repeat=n)]
    encoded={t:i for i,t in enumerate(events)}
    code="["+",".join("(.error ()," + str(h).lower()+")" if x is None
                      else "(.ok "+str(x)+","+str(h).lower()+")" for x,h in events)+"]"
    return traces,encoded,code


def setup(a=0,b=1):
    traces,enc,code=small(a,b)
    ts=[[enc[x] for x in t] for t in traces]
    return f"""def events : List (Event Nat Unit) := {code}
def traces : List (List (Event Nat Unit)) :=
  ({ts} : List (List Nat)).map fun l => l.map fun i => events[i]?.getD a0
"""


def run(where,build=False):
    code=setup()+"""#eval do
  for d in [:4] do
    for t in traces do
      IO.println ((ViewIndex.index [t] id d).map fun (v : View Nat Unit) =>
        [v.1.length,v.2.length])
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert rows==[[[len(q),len(y)] for q,y in views(t,d)] for d in range(4) for t in small()[0]]
    print(len(rows),"indexed cut shapes")
