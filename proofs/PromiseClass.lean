import PromisePrice
namespace Envelope
namespace Promise
open Transcript PairOracle
variable {m a b i j k : Nat} {α : Type} {P : Nat → Prop} {F : Nat → α}

open Classical in
noncomputable def size (xs : Word) (P : Nat → Prop) :=
  (xs.filter (fun i => decide (P i))).length

theorem partition (xs : Word) (P : Nat → Prop) (F : Nat → α) (y : α) :
    size xs (fun i => P i ∧ F i=y) + size xs (fun i => P i ∧ F i≠y) = size xs P := by
  induction xs with
  | nil => rfl
  | cons i xs ih =>
    by_cases z : P i <;> by_cases h : F i=y <;>
      simp [size,z,h] at * <;> omega

noncomputable def population (m : Nat) (P : Nat → Prop) :=
  size (0::PrivateQuery.labels m) P
noncomputable def keep (m : Nat) (P : Nat → Prop) (F : Nat → α) (y : α) :=
  population m (fun i => P i ∧ F i=y)

theorem accounting (m : Nat) {y : α} (e : P 0 → F 0=y) :
    keep m P F y + (exceptions m P F y).length = population m P := by
  have h := partition (0::PrivateQuery.labels m) P F y
  have z : ¬(P 0 ∧ F 0≠y) := fun b => b.2 (e b.1)
  have f : size (0::PrivateQuery.labels m) (fun i => P i ∧ F i≠y) =
      (exceptions m P F y).length := by
    simp [size,z,exceptions]
    apply congrArg List.length
    apply List.filter_congr
    intro i _
    apply Bool.eq_iff_iff.mpr
    simp only [decide_eq_true_eq]
  rw [f] at h
  exact h

def Largest (m : Nat) (P : Nat → Prop) (F : Nat → α) (y : α) :=
  (P 0 → F 0=y) ∧ ∀ z, (P 0 → F 0=z) → keep m P F z ≤ keep m P F y

theorem existsLargest (m : Nat) (P : Nat → Prop) (F : Nat → α) :
    ∃ y, Largest m P F y := by
  let pred := fun n => ∃ y, (P 0 → F 0=y) ∧ (exceptions m P F y).length=n
  obtain ⟨_,⟨y,e,rfl⟩,b⟩ := least (p:=pred) ⟨_,F 0,fun _ => rfl,rfl⟩
  refine ⟨y,e,fun z l => ?_⟩
  have := b _ ⟨z,l,rfl⟩
  have := accounting m e
  have := accounting m l
  omega

theorem formula {y : α} (h : Largest m P F y) (k : Nat) :
    Can m (Target.observe m) (Task P F k) ↔
    (population m P - keep m P F y + 1)/2 ≤ k := by
  rw [exactPrice]
  have := accounting m h.1
  constructor
  · rintro ⟨z,e,r⟩
    have := h.2 z e
    have := accounting m e
    omega
  exact fun _ => ⟨y,h.1,by omega⟩

theorem empty (m : Nat) (F : Nat → α) :
    Can m (Target.observe m) (Task (fun _ => False) F 0) :=
  ⟨.stop (F 0),fun _ _ h => h.elim⟩

#print axioms formula
#print axioms existsLargest
end Promise
end Envelope
