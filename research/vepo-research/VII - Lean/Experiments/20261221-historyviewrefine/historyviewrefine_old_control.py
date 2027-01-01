"""Test old feasibility for opposing goals against the one-slot decision point."""
from ast import literal_eval
from historyviewrefine_controls import execute


def run(where,build=False):
    code="""#eval do
  for ws in [coarse,fineMenu] do
    for i in [:4] do
      for j in [:4] do
        for size in [:3] do
          let c : Cap (List Bool) := ⟨size,size,fun _ => 1⟩
          let t := [acq 0,acq 1,acq i,use 0]
          let u := [acq 0,acq 1,acq j,use 1]
          IO.println ((List.range 5).map fun d =>
            (ViewInterval.accepts [t,u] [] (encodeMenu ws) t c d).toNat)
"""
    rows=list(map(literal_eval,execute(where,code)))
    expected=[]
    for key in ([0,1,2,2],[0,1,2,3]):
        for i in range(4):
            for j in range(4):
                for size in range(3):
                    expected.append([size>0 and (size>1 or d>=2 or
                                     (key[i]!=key[j] and (i==0 or j==1 or d==1)) or
                                     (d==1 and (i==0 or j==1))) for d in range(5)])
    assert rows==expected,[(i,r,e) for i,(r,e) in enumerate(zip(rows,expected)) if r!=e][:8]
    print(len(rows)*5,"old decisions")
