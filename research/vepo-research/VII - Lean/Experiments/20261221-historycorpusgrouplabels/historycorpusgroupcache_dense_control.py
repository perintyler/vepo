"""Compare Lean dense ranks and signatures while ignoring false comparator rows."""
from historycorpusgroupcache_site_control import execute,literal_eval


def run(where,build=False):
    src="""def ts : List (List (Event Nat Nat)) :=
  [[(.ok 0,true),(.ok 0,true),(.ok 2,true),(.ok 1,false),(.ok 3,false)]]
def agrees (x y : Nat) := if x=0 ∨ x=2 then x==y else true
#eval (List.range 4).map (Numbering.number ts agrees)
#eval (List.range 4).map (dense ts agrees)
#eval (List.range 4).map (key id (build ts agrees 3 2 id))
#eval (List.range 4).map (key id (build ts agrees 3 1 id))
"""
    raw,dense,good,short=map(literal_eval,execute(where,src))
    assert raw==[0,3,2,3] and set(dense)=={0,1,2}
    assert good==[x^dense[0] for x in dense]
    assert len(set(short))==2 and good[1]==good[3]
    print("gaps removed, only comparisons from demands needed, insufficient bits collide")
