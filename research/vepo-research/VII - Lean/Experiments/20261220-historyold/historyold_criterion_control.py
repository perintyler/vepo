"""Compare the zero-target decision to a profile enumeration on finite lists."""
from ast import literal_eval
from historyold_controls import execute
from historyatomic_face_control import matches


def expected(t,s):
    src=[w for w in t if len(set(w))>1]
    dst=[w for w in s if len(set(w))>1]
    if not src:
        return 2 if dst else None
    return min((len(set(w)) for w in dst if not any(matches(u,w) for u in src)),default=None)


def run(where,build=False):
    policies=[[],[[]],[[7,7]],[[0,1]],[[0,0,1]],[[0,1,2]],[[0,0,0,1]],[[7,8],[8,7,6]]]
    code=f"""def ps : List (List Word) := {policies}
#eval do
  for k in List.range 4 do
    for s in ps do
      IO.println (ps.map fun t => if good k t s then 1 else 0)"""
    lines=execute(where,code)
    assert len(lines)==32
    for i,row in enumerate(lines):
        k,j=divmod(i,len(policies))
        thresholds=[expected(t,policies[j]) for t in policies]
        assert literal_eval(row)==[int(z is None or k<z) for z in thresholds]
    print("256 decisions across empty, repeated and mixed policies")
