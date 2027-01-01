"""Compare executable supply on repeated labels and selected faces."""
from ast import literal_eval
from historysolver_controls import execute
from historyatomic_face_control import matches


def run(where,build=False):
    words=[[],[99],[7,7],[0,1],[1,1,0],[0,0,0,1],[2,0,3],[5,6,7,7],
           [11,11,9,11,9],[3,4,3,5,6],[5,3,2,1]]
    targets=words[3:]
    code=f"""def us : List Word := {words}
def vs : List Word := {targets}
#eval do
  for u in us do IO.println (vs.map fun v => if supplies u v then 1 else 0)"""
    rows=execute(where,code)
    for u,row in zip(words,rows,strict=True):
        assert literal_eval(row)==[int(len(set(u))>=2 and matches(u,v)) for v in targets]
    # The ratio-only helper accepts the empty source vacuously. Enforce mixedness.
    assert matches([],[0,1]) and not any(literal_eval(rows[0]))
    assert matches([0,1,2],[0,0,1])
    assert not matches([0,1],[0,0,1])
    print(len(words)*len(targets),"finite supply comparisons including relabeling and collisions")
