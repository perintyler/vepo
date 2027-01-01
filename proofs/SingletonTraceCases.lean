import SingletonTraceCheck
namespace Cache
namespace SingletonTrace
open Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

def source : List (List (Event Nat Unit)) :=
  [[(.ok 0,false),(.ok 0,true)]]

def left : Label Nat Unit Nat := fun _ t => t.length
def right : Label Nat Unit Nat := fun q _ => q.length

def enough : Cap Nat := ⟨1,1,fun _ => 1⟩

def statuses (g : Label Nat Unit Nat) :=
  Compile.test source g id enough ::
    ([.ok 0,.ok 1,.error ()] : List (Except Unit Nat)).map
      fun r => Compile.test (augmented source [r]) g id enough

theorem casesLaw :
    statuses left=[true,false,false,false] ∧ statuses right=[true,true,false,false] := by
  decide +kernel

theorem leftOnly :
    Compile.policy source left id (before left (.ok 0))=[0] ∧
    Compile.policy source left id (after left (.ok 0))=[] := by
  decide +kernel

theorem rightOnly :
    Compile.policy source right id (before right (.ok 1))=[] ∧
    Compile.policy source right id (after right (.ok 1))=[0] := by
  decide +kernel

theorem failed :
    ¬∃ c u, Follows (corpus (augmented source [.error ()])) right id c u := by
  have e : allows source [.error ()] right id=false := by decide +kernel
  rintro ⟨c,u,p⟩
  have a := Compile.law.mpr (show ∃ v, Follows _ _ _ c v from ⟨u,p⟩)
  rw [test,e] at a
  simp at a

#print axioms casesLaw
#print axioms leftOnly
#print axioms rightOnly
#print axioms failed
end SingletonTrace
end Cache
