"""Check executable implication and prices against independent projection."""
from ast import literal_eval
from historysolver_controls import execute
from historyinterface_cap_control import project
from historyadd_union_control import maxima,covers
from historykcost_profile_control import profile


def run(where,build=False):
    families=[[],[[5,5]],[[1,2]],[[7,7,9]],[[7,8,9]],[[1,1,1,2]],[[1,1,2,3]],
              [[0,1,2],[0,0,0,1],[0,0,1]],[[7,8],[7,8]]]
    src=f"""def policies : List (List Word) := {families}
#eval do
  for k in List.range 4 do
    for s in policies do
      IO.println (price k s :: policies.map fun t => if accept k t s then 1 else 0)"""
    rows=execute(where,src)
    assert len(rows)==4*len(families)
    for i,row in enumerate(rows):
        k,j=divmod(i,len(families))
        ps=project(families[j],k)
        expected=[len(maxima(ps))]
        for source in families:
            qs={profile(w) for w in source if len(set(w))>=2}
            expected.append(int(all(any(covers(q,p) for q in qs) for p in ps)))
        assert literal_eval(row)==expected
    print("36 prices and 324 implication decisions, including empty inputs and duplicate words")
