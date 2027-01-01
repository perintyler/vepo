"""Independent rescoring of two-way witnesses for arbitrary graph pairs."""
from ast import literal_eval
from itertools import product
from panel_controls import execute
from suite_batch_control import subsets
from suite_probe_control import passes


def run(where,build=False):
    graphs=subsets([(1,0),(2,0),(2,1)])
    cases=[(a,b,[1,2]) for a,b in product(graphs,repeat=2)]
    a=[(3,0),(4,0)]
    b=[(3,1),(4,1)]
    cases.extend([(a,b,[3,4]),(b,a,[3,4]),(a,a+b,[3,4]),
                  ([(2,0)],[(2,1),(1,0)],[0,2]),([],[],[])])
    src="""def duelText (a b : Edges) (ids : Word) : String :=
  let t := splitTest ids a b
  if t.isNone != (WalkLayers.compare a b ids).isNone then "error" else
  match t with
  | none => "same"
  | some r => toString (r.word,r.label,r.limit)
"""
    src+="".join(f"#eval IO.println (duelText {a} {b} {ids})\n" for a,b,ids in cases)
    out=execute(where,src)
    for (a,b,ids),line in zip(cases,out,strict=True):
        if line!="same":
            w,(c,n)=literal_eval(line)
            assert set(w)<=set(ids) and len(w)>=2
            assert passes(a,(w,c,n))!=passes(b,(w,c,n))
    assert out[-5:][2]=="same" and out[-1]=="same"
    assert all(out[i]!="same" for i in [-5,-4,-2])
    print(len(cases),"pairs,",len(cases)-out.count("same"),"witnesses rescored",out[-5:])
