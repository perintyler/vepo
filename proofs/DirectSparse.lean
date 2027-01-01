import DirectAxis
namespace Envelope
namespace DirectSum
open Transcript
variable {X D α β : Type} [DecidableEq X] {m k : Nat} {x y : X}

theorem sparse (es : Events D X) (F : X → Nat → α) (legal : (X → Nat) → Prop)
    (axis : Axis m es F legal) (bounded : ∀ w, legal w → ∀ x, w x≤m) (k : Nat) :
    (∃ t : Plan X D α, ∀ w, legal w →
      readout (oracle m w) t=output es F w ∧ (trace (oracle m w) t).length ≤ k) ↔
    total m es F ≤ k := by
  constructor
  · rintro ⟨t,h⟩
    exact Nat.le_trans (axisLower axis (t:=t) (fun w h' => (h w h').1)) (h _ axis.1).2
  intro z
  obtain ⟨t,h,b⟩ := (optimum m es F k).mpr z
  exact ⟨_,fun w u => ⟨h _ (bounded _ u),b _ (bounded _ u)⟩⟩

def events : Events Unit Bool := [.ok false,.error (),.ok true,.ok false]
def diag (w : Bool → Nat) := w false=w true ∧ w false≤1

theorem coupled :
    (∃ t : Plan Bool Unit Nat, ∀ w, diag w →
      readout (oracle 1 w) t=output events (fun _ => id) w ∧
      (trace (oracle 1 w) t).length ≤ 1) ∧
    total 1 events (fun _ => id) = 2 := by
  constructor
  · obtain ⟨t,h⟩ := (Target.identity 1 1).mpr (by decide)
    let go (i : Nat) : Plan Bool Unit Nat := .stop (replay events (fun _ => i))
    refine ⟨attach false go t,fun w z => ?_⟩
    obtain ⟨v,b⟩ := h (w false) z.2
    rw [(joinLaw _ _ _ _ _).1,(joinLaw _ _ _ _ _).2,v]
    refine ⟨agree.mpr (fun x _ => ?_),b⟩
    cases x
    · rfl
    exact z.1
  have length : (ids events).length=2 := by
    have r : [false,true].Nodup := by decide
    have e (i) : i ∈ ids events ↔ i ∈ [false,true] := by
      rw [mem];cases i <;> simp [events]
    exact Nat.le_antisymm ((distinct _).length_le_of_subset (fun _ => (e _).mp))
      (r.length_le_of_subset (fun _ => (e _).mpr))
  have f : Target.active 1 id = PrivateQuery.labels 1 := List.filter_eq_self.mpr (by
    intro i p;simp only [decide_eq_true_eq];exact Nat.ne_of_gt (PrivateQuery.listed.mp p).1)
  unfold total fee
  simp only [f]
  have y : ∀ xs : List Bool, (xs.map (fun _ => ((PrivateQuery.labels 1).length+1)/2)).sum =
      xs.length := by
    intro xs;induction xs <;> simp_all [PrivateQuery.labels] <;> omega
  exact (y _).trans length

#print axioms sparse
#print axioms coupled
end DirectSum
end Envelope
