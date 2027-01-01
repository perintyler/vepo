import PromisePrune
namespace Envelope
namespace Promise
open Transcript PairOracle
variable {m a b i j k : Nat} {α : Type} {P : Nat → Prop} {F : Nat → α}

open Classical in
noncomputable def exceptions (m : Nat) (P : Nat → Prop) (F : Nat → α) (y : α) :=
  (PrivateQuery.labels m).filter (fun i => decide (P i ∧ F i≠y))

theorem listed {y : α} :
    i ∈ exceptions m P F y ↔ Scalar.privateID m i ∧ P i ∧ F i≠y := by
  simp [exceptions,PrivateQuery.listed,Scalar.privateID]

def Fits (m : Nat) (P : Nat → Prop) (F : Nat → α) (k : Nat) :=
  ∃ y, (P 0 → F 0=y) ∧ (exceptions m P F y).length ≤ 2*k

def Task (P : Nat → Prop) (F : Nat → α) (k a : Nat) (z : α) (n : Nat) :=
  P a → z=F a ∧ n≤k

theorem necessary (h : Can m (oracle m) (Task P F k)) : Fits m P F k := by
  obtain ⟨u,f⟩ := h
  let t := prune (F 0) k u
  let y := readout (oracle m 0) t
  have correct (i) (v : i≤m) (p : P i) : readout (oracle m i) t=F i :=
    ((pruned (F 0) k u _).2 (f i v p).2).trans (f i v p).1
  refine ⟨y,fun p => (correct 0 (Nat.zero_le _) p).symm,?_⟩
  have z : exceptions m P F y ⊆ points (trace (oracle m 0) t) := by
    intro i x
    obtain ⟨g,p,b⟩ := listed.mp x
    exact Classical.byContradiction fun e => b ((correct i g.2 p).symm.trans (silent t e).symm)
  have d : (exceptions m P F y).Nodup := List.Nodup.sublist List.filter_sublist List.nodup_range'
  have r := d.length_le_of_subset z
  rw [count] at r
  exact Nat.le_trans r (Nat.mul_le_mul_left _ (pruned _ _ _ _).1)

theorem sufficient (h : Fits m P F k) : Can m (Target.observe m) (Task P F k) := by
  classical
  obtain ⟨y,e,b⟩ := h
  let G := fun i => if P i then F i else y
  have z : G 0=y := by unfold G;split <;> grind
  have r : Target.active m G = exceptions m P F y := by
    unfold Target.active exceptions
    apply List.filter_congr
    intro i _
    apply Bool.eq_iff_iff.mpr
    simp only [decide_eq_true_eq,z]
    unfold G
    grind
  obtain ⟨t,g⟩ := (Target.withoutAdvice m G k).mpr (by rw [r];omega)
  exact ⟨_,fun a v p => ⟨(g a v).1.trans (ite_eq_left p),(g a v).2⟩⟩

theorem exactPrice (m : Nat) (P : Nat → Prop) (F : Nat → α) (k : Nat) :
    Can m (Target.observe m) (Task P F k) ↔ Fits m P F k :=
  ⟨fun h => necessary ((equivalent _ _).mp h),sufficient⟩

#print axioms exactPrice
end Promise
end Envelope
