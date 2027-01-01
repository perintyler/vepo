import BatchCompile
namespace Envelope
namespace Batch
open Counts Guarded Winners
variable {w s xs ys : Word} {cs : Rules} {c : Clause} {p : Rule Nat} {k m : Nat}
open Duel
variable {T U : Table} {ids ls rs u : Word} {i B : Nat} {q : Query}
  {I : Nat → Prop} {H G : Row}

def target (T : Table) (ids ls u : Word) (i : Nat) : Task :=
  ⟨choices T ids i,rules T ls u i⟩

theorem alternative (h : Correct q) :
    Feasible (target T ids ls u i) ↔ possible q T ids ls u i = true := by
  have e : possible q T ids ls u i = true ↔
      greatest q (rules T ls u i) (choices T ids i) ≠ [] := by simp [possible]
  rw [e,nonempty h]
  refine ⟨?_,fun ⟨w,r,g,_⟩ => ⟨w,r,g⟩⟩
  rintro ⟨w,t,a⟩
  refine ⟨w,t,a,?_⟩
  rintro rfl
  have := a (mandatory enough) (by simp [target,rules])
  simp [mandatory,Meets,enough] at this

def side (T U : Table) (ids ls rs : Word) :=
  ls.map fun i => target (mix T U) ids (tags ls rs) [] (2*i+1)

theorem sideLaw (h : Correct q) :
    (∃ t ∈ side T U ids ls rs, Feasible t) ↔ winsAny q T U ids ls rs = true := by
  rw [winsAny,List.any_eq_true]
  constructor
  · rintro ⟨t,m,a⟩
    obtain ⟨i,e,rfl⟩ := List.mem_map.mp m
    exact ⟨_,e,(alternative h).mp a⟩
  rintro ⟨x,e,a⟩
  exact ⟨_,List.mem_map.mpr ⟨x,e,rfl⟩,(alternative h).mpr a⟩

def testBoth (q : Query) (T U : Table) (ids ls rs : Word) :=
  ask q (compile (side T U ids ls rs ++ side U T ids rs ls))

theorem both (h : Correct q) :
    testBoth q T U ids ls rs = true ↔
    winsAny q T U ids ls rs = true ∨ winsAny q U T ids rs ls = true := by
  rw [testBoth,single h,← sideLaw h,← sideLaw h]
  simp only [List.mem_append]
  grind

def check (q : Query) (T U : Table) (ids ls rs : Word) :=
  (mismatch T U ids).isNone && !(testBoth q T U ids ls rs)

theorem checkLaw (c : Correct q) :
    check q T U ids ls rs = true ↔ equivalent q T U ids ls rs = true := by
  simp only [check,equivalent,Bool.and_eq_true,Bool.not_eq_true',Bool.eq_false_iff,ne_eq,both c]
  grind

theorem history (c : Correct q) (h : Valid H I T) (g : Valid G I U)
    (l : Listed I H ids ls) (r : Listed I G ids rs) (a : Bound I H B) (b : Bound I G B) :
    check q T U ids ls rs = true ↔ Substitutable I H G :=
  (checkLaw c).trans (Guarded.equivalence c h g l r a b)

open Duel.Data
def run (q : Query) (ids ls rs : Word) (T U : Table) :=
  check q (restrict ls T) (restrict rs U) ids ls rs

theorem runLaw (c : Correct q) : run q ids ls rs T U = true ↔
    Substitutable (visible ids) (row ids ls T) (row ids rs U) :=
  (checkLaw c).trans (Guarded.runLaw c)

theorem localLaw : run localQuery ids ls rs T U = true ↔
    Substitutable (visible ids) (row ids ls T) (row ids rs U) :=
  runLaw verified

#print axioms history
#print axioms runLaw
#print axioms localLaw
end Batch
end Envelope
