import FloodTest
namespace Envelope
namespace SearchWidth
open Edits Atomic Capping Duel.Data Winners Guarded
variable {ids ts : Word} {T U V R : Table} {j k B : Nat} {q : Query}

def solve (q : Query) (ids ts : Word) (T U : Table) : Option Nat :=
  if equal ids ts T U then some 0
  else if Guarded.run q ids ts ts T U then
    (List.range (width ids+1)).find? (test q ids ts T U)
  else none

theorem failure (c : Guarded.Correct q) :
    solve q ids ts T U = none ↔ ¬ Edits.Same ids ts T U := by
  rw [solve]
  split
  · rename_i e
    simp [sameAgree (equalLaw.mp e)]
  split
  · rename_i a
    have h : Edits.Same ids ts T U := (Guarded.runLaw c).mp a
    have y := (testLaw c).mpr (upper h)
    rw [List.find?_eq_none]
    exact ⟨fun z => False.elim (z _ (List.mem_range.mpr (Nat.lt_succ_self _)) y),
      fun u => False.elim (u h)⟩
  rename_i h
  exact ⟨fun _ z => h ((Guarded.runLaw c).mpr z),fun _ => rfl⟩

theorem leastBudget (c : Guarded.Correct q) (e : solve q ids ts T U = some k) :
    Linked ids ts k T U ∧ ∀ l, Linked ids ts l T U → k ≤ l := by
  rw [solve] at e
  split at e
  · rename_i h
    obtain rfl := Option.some.inj e
    exact ⟨.base (equalLaw.mp h),fun _ _ => Nat.zero_le _⟩
  split at e
  · obtain ⟨v,i,b,z,r⟩ := List.find?_eq_some_iff_getElem.mp e
    simp only [List.getElem_range] at z r
    refine ⟨(testLaw c).mp v,fun l w => Nat.le_of_not_gt ?_⟩
    intro g
    have t := r l (by omega)
    simp [(testLaw c).mpr w] at t
  contradiction

theorem exact (c : Guarded.Correct q) :
    solve q ids ts T U = some k ↔
      Linked ids ts k T U ∧ ∀ l, Linked ids ts l T U → k ≤ l := by
  refine ⟨leastBudget c,fun ⟨w,h⟩ => ?_⟩
  cases e : solve q ids ts T U with
  | none => exact False.elim ((failure c).mp e (endpoints w))
  | some l =>
    obtain ⟨v,r⟩ := leastBudget c e
    exact congrArg some (Nat.le_antisymm (r k w) (h l v))

#print axioms failure
#print axioms exact
end SearchWidth
end Envelope
