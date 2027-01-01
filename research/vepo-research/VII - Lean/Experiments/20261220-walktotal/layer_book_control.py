"""Check total observers and history equivalence under reordering."""
from itertools import product
from walk_layer_controls import execute
from layer_radius_control import subsets
from walk_choice_control import bundle, report


def proof(g,w):
    return f"example : some (observe {g} {w}) = {report(g,w)} := by decide +kernel\n"


def run(where,build=False):
    cases=[([],[]),([], [9]),([], [1,2]),([], [2,2]), ([(1,2),(2,1)],[1,2]),
           ([(1,0),(2,0)],[2,1,2]), ([(3,2),(3,1),(2,0),(1,0)],[2,3,1])]
    src="".join(proof(es,w) for es,w in cases)
    src+="""def sameHistory (es gs : Edges) (ids : Word) (f g : Bundle) :=
  let outcome := (WalkLayers.compare es gs ids).isNone
  let other := decideHistory ids es gs (readBook f) (readBook g)
  if other.map Option.isNone == some outcome then toString outcome else "disagree"
"""
    def external(es):
        return [(x,ds[::-1]) for x,ds in bundle(es,[1,2])[::-1]]
    graphs=subsets([(1,0),(2,0),(2,1)])
    for a,b in product(graphs,repeat=2):
        src+=f"#eval IO.println (sameHistory {a} {b} [1,2] {external(a)} {external(b)})\n"
    out=execute(where,src)
    assert len(out)==64 and set(out)=={"true","false"}
    print(len(cases),"kernel reports, 64 pairs,",out.count("true"),"equivalent")
