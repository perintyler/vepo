import TargetModel
namespace Envelope
namespace Target
open QueryDAG Transcript Pool
variable {m a b i j k x y n : Nat} {w : Word} {q : Q} {E : Extension} {α : Type}

open Classical in
noncomputable def active (m : Nat) (F : Nat → α) :=
  (PrivateQuery.labels m).filter (fun i => decide (F i ≠ F 0))

theorem membership {F : Nat → α} :
    i ∈ active m F ↔ Scalar.privateID m i ∧ F i≠F 0 := by
  simp [active,PrivateQuery.listed,Scalar.privateID]

abbrev Plan (α : Type) := List Pricing.Seed → (Q → Nat → Prop) → Tree Q Result α
def run (f : Plan α) (m a : Nat) := f (book m) (totals m a)
def Correct (m : Nat) (F : Nat → α) (f : Plan α) :=
  ∀ a ≤ m, readout (observe m a) (run f m a) = F a

theorem lowerBound {F : Nat → α} {f : Plan α} (h : Correct m F f) :
    (active m F).length ≤ 2*(trace (observe m 0) (run f m 0)).length := by
  let t := emulate m (run f m 0)
  have d : (active m F).Nodup := List.Nodup.sublist (List.filter_sublist) List.nodup_range'
  have r (i) (g : i≤m) : readout (deep m i) t=F i := by
    have e : run f m i=run f m 0 := by rw [run,graphFree,run]
    rw [← h i g,e]
    exact (simulate _ _ _).1
  have apart (i : Nat) (x : i ∈ active m F) :
      readout (deep m 0) t ≠ readout (deep m i) t := by
    obtain ⟨p,z⟩ := membership.mp x
    rw [r 0 (Nat.zero_le _),r i p.2]
    exact Ne.symm z
  have b := Transcript.count (deep m 0) (deep m) t _ (tag m) d (fun _ _ _ e => hit e) apart
  exact Nat.le_trans b (Nat.le_of_eq (simulate m 0 (run f m 0)).2)

#print axioms lowerBound
end Target
end Envelope
