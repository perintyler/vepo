"""Run graph-only interval compilation and replay from end to end."""
from walk_layer_controls import execute


pre="""def endToEnd (lo hi : Edges) (ids : Word) :=
  match WalkLayers.compile lo hi ids with
  | none => "invalid"
  | some none => "same"
  | some (some p) =>
    let top := verify hi p
    let bottom := verify lo p
    let below := verify [] p
    if top==some true && bottom==some false && below==some false then "different" else "error"
"""


def case(lo,hi,ids):
    return f"#eval IO.println (endToEnd {lo} {hi} {ids})\n"


def run(where,build=False):
    examples=[([],[],[]), ([(1,0)],[],[1]), ([(1,0)],[(1,0),(0,1)],[0,1]),
              ([],[(1,0)],[1]), ([(2,1),(1,0)],[(2,1),(1,0),(2,0)],[0,2]),
              ([(2,1)],[(2,1),(3,0)],[2,1,3]), ([(1,0)],[(1,0),(2,0)],[1,2])]
    out=execute(where,pre+"".join(case(*r) for r in examples))
    assert out==["same","invalid","different","same","different","same","different"],out
    print("book-free replays",out)
