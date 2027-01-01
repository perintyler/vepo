"""Run the Lean plan with simulated membership of the generated agreements."""
from historybasis_controls import execute
from historydag_cut_control import emit
from historyatomic_probe_control import separates
from historybasis_list_control import items,indices,implies,edges,N


def run(where,build=False):
    cases=[(items[i],items[i][0]) for i in [5,6]]
    tested=[]
    for (w,_),(hi,lo,*_) in zip(cases,emit(where,cases),strict=True):
        tested.append([len(set(t))>=2 and separates(hi,lo,sorted(set(w)),t) for t in items])
    for k,j in enumerate([5,6]):
        assert tested[k]==[row[j] for row in edges]
    src="""#eval do
  let xs : List Word := [[0,0,0,1],[0,1,2]]
  let t := plan xs
  for a in [false,true] do
    for b in [false,true] do
      let r := fun w : Word => if w.length=4 then a else b
      IO.println (readout r t,(trace r t).length)
  let z := plan [[],[2],[1,1]]
  IO.println (readout (fun _ => true) z,(trace (fun _ => true) z).length)
"""
    lines=execute(where,src)
    assert lines==["(true, 2)","(false, 2)","(false, 1)","(false, 1)","(true, 0)"]
    for q in range(1<<N):
        a,b=[not any(values[j] for j in indices(q)) for values in tested]
        assert (lines[2*a+b]=="(true, 2)")==implies(q,(1<<N)-1)
    print(1<<N,"source policies, four answer traces and zero-call trivial list")
