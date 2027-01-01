"""Cross-check classifications and independently rescore exposed witnesses."""
from ast import literal_eval
from suite_controls import execute
from suite_probe_control import passes, answer, families
from suite_batch_control import bundle


pre="""def showLoss (lo hi : Edges) (ids : Word) (b : Bundle) : String :=
  let f := readBook b
  let t := Conformance.inspect lo hi ids f
  if t.map Option.isNone != oneBook lo hi ids f then "disagree" else
  match t with
  | none => "invalid"
  | some none => "equal"
  | some (some r) => toString (r.word,r.label,r.limit)
"""


def emit(lo,hi,ids,b=None):
    cert=bundle(hi,ids) if b is None else b
    return f"#eval IO.println (showLoss {lo} {hi} {ids} {cert})\n"


def read(line,lo,hi):
    w,(c,n)=literal_eval(line)
    assert answer(hi,w)==(n,c) and not passes(lo,(w,c,n))
    return w,c,n


def run(where,build=False):
    rows=[(lo,hi,[1,2]) for lo,hi,_ in families([(1,0),(2,0),(2,1)])]
    rows.extend([([],[],[]), ([(1,0)],[(1,0),(0,1)],[0,1]),
                 ([(2,1)],[(2,1),(1,0)],[2,1])])
    src=pre+"".join(emit(*r) for r in rows)
    src+=emit([(1,0)],[],[1])+emit([],[(1,0)],[1],[])
    out=execute(where,src)
    assert out[-2:]==["invalid","invalid"] and out[-5]=="equal" and out[-3]=="equal"
    count=0
    for (lo,hi,ids),line in zip(rows,out[:-2],strict=True):
        if line!="equal":
            w,c,n=read(line,lo,hi)
            assert set(w)<=set(ids) and len(w)>=2
            print(lo,hi,w,c,n)
            count+=1
    assert count>0
    print(count,"losses rescored in",len(rows),"valid cases, two rejections")
