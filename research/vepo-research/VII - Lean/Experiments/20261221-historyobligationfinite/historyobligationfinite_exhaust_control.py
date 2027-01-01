"""Run the Lean checker on explicit finite graph inputs."""
from ast import literal_eval
from historyobligations_graph_control import small,models,forced
from historyobligationfinite_controls import execute


def evaluate(where,cases):
    code="""def arc (e : Nat × Nat × Nat × Nat) : Arc Nat Nat Nat :=
  let (i,k,b,j) := e
  ⟨i,(if k=99 then .error 0 else .ok k,b==1),j⟩
def trial (n : Nat) (es : List (Nat × Nat × Nat × Nat)) (st : List Nat)
    (slots size : Nat) (ws : List Nat) : IO Unit := do
  let g := es.map arc
  let cap : Cap Nat := ⟨slots,size,fun k => ws[k]?.getD 999⟩
  let w := table g
  IO.println ((Holding.check g st cap).toNat,(List.range n).map (holding w))
#eval do
"""
    for n,g,starts,(slots,size,weight) in cases:
        edges=[(i,99 if k is None else k,int(h),j) for i,k,h,j in g]
        code+=f"  trial {n} {edges} {starts} {slots} {size} {list(weight)}\n"
    for (n,g,starts,cap),line in zip(cases,execute(where,code),strict=True):
        bit,rows=literal_eval(line)
        assert all(len(r)==len(set(r)) for r in rows)
        assert list(map(set,rows))==forced(n,g)
        yield bool(bit),tuple(map(set,rows))


def run(where,build=False):
    cases=[(2,g,[0] if i%2 else [],(2,1,(1,1))) for i,g in enumerate(small())]
    accepted=0
    for i in range(0,len(cases),50):
        chunk=cases[i:i+50]
        for case,(bit,rows) in zip(chunk,evaluate(where,chunk),strict=True):
            valid=list(models(*case))
            assert bit==bool(valid)
            if bit:
                assert rows in valid
                accepted+=1
    print(len(cases),"Lean decisions,",accepted,"accepted policies")
