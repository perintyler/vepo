"""Check the view projection on out-of-range aliases and empty traces."""
from ast import literal_eval
from historycorpusgroupcache_controls import execute


def run(where,build=False):
    src="""def ts : List (List (Event Nat Nat)) :=
  [[(.error 0,true),(.ok 3,false),(.ok 1,false)],[(.ok 0,true)]]
#eval (List.range 6).map (site 2)
#eval Support.entries ts
#eval Numbering.hits ts
#eval [0,1,3].map (key id (build ts (fun x y => x==y) 2 3 id))
#eval [0,1,3].map (key id (build ts (fun x y => x==y) 3 1 id))
#eval [0,1,3].map (key id (build ([] : List (List (Event Nat Nat))) (fun x y => x==y) 3 0 id))
"""
    sites,xs,demands,bad,good,empty=map(literal_eval,execute(where,src))
    assert sites==[0,1,2,0,0,0] and xs==[3,1,0] and demands==[0]
    assert bad[0]==bad[2]
    assert good[0]!=good[1]==good[2]
    assert empty==[0,0,0]
    print("out-of-range collision, successful support, absent keys and empty menu")
