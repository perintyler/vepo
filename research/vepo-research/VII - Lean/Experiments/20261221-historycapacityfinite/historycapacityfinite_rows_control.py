"""Run Lean interval comparison on small graph instances."""
from historycapacityfinite_controls import execute
from historycapacityinterval_range_control import cases,decisions,profile,criterion,box,product
from historyobligations_graph_control import models
from ast import literal_eval


def fmt(case):
    n,g,st=case
    return str([(s,99 if k is None else k,int(b),t) for s,k,b,t in g])+" "+str(st)


def trial(where,jobs):
    script="""abbrev Tuple := Nat × Nat × Nat × Nat
def unpack (z : Tuple) : Arc Nat Nat Nat :=
  let (s,k,b,t) := z
  ⟨s,(if k=99 then .error 0 else .ok k,b==1),t⟩
def showResult (r : List Tuple) (i : List Nat) (t : List Tuple) (j : List Nat)
    (m : Nat) (a b : List Nat) : IO Unit := do
  let g := r.map unpack
  let h := t.map unpack
  let lo := fun k => a[k]?.getD 0
  let hi := fun k => b[k]?.getD 0
  let choices := tests g h m lo hi
  let bit := compareAll g i h j m lo hi
  let answer := BudgetCompare.find g i h j m lo hi
  let cert := match answer with
    | none => []
    | some c => c.entries::c.bytes::(List.range a.length).map c.weight
  IO.println ([bit.toNat,choices.length]++cert)
#eval do
"""
    for a,b,m,lo,hi in jobs:
        script+=f"  showResult {fmt(a)} {fmt(b)} {m} {list(lo)} {list(hi)}\n"
    for (a,b,m,lo,hi),line in zip(jobs,execute(where,script),strict=True):
        ok,n,*answer=literal_eval(line)
        assert n==1+len({s for s,k,z,t in b[1]})
        assert bool(ok)==criterion(profile(a),profile(b),m,lo,hi)
        assert bool(answer)!=bool(ok)
        if answer:
            slots,size,*w=answer
            assert m<=size and all(x<=y<=z for x,y,z in zip(lo,w,hi,strict=True))
            cap=(slots,size,tuple(w))
            assert next(models(*a,cap),None) is not None
            assert next(models(*b,cap),None) is None
        yield answer


def run(where,build=False):
    gs=list(cases())
    jobs=[(g,h,1,(0,1),(2,3)) for g,h in product(gs[:5],repeat=2)]
    failures=sum(bool(v) for v in trial(where,jobs))
    assert 0<failures<len(jobs)
    print(len(jobs),"empty, invalid and singleton graph comparisons,",failures,"separators")
