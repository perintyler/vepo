import DirectCollect
namespace Envelope
namespace DirectSum
open Transcript
variable {X D α β : Type} [DecidableEq X] {m k : Nat} {x y : X}

theorem optimum (m : Nat) (es : Events D X) (F : X → Nat → α) (k : Nat) :
    (∃ t, Correct m es F t ∧ ∀ world : X → Nat, (∀ x, world x≤m) →
      (trace (oracle m world) t).length ≤ k) ↔ total m es F ≤ k := by
  constructor
  · rintro ⟨t,h,v⟩
    exact Nat.le_trans (lowerBound h) (v _ (fun _ => Nat.zero_le _))
  intro h
  have z (world) (b : ∀ x, world x ≤ m) :=
    gathered es F world b (ids es) (fun i => F i 0) (fun _ u v => (v u).elim)
  exact ⟨_,fun w b => (z w b).1,fun w b => Nat.le_trans (Nat.le_of_eq (z w b).2) h⟩

theorem contract {R C : Type} (es : Events D X) (p : X → JointCost.Policy m R C) (k : Nat) :
    (∃ t, Correct m es (fun x => JointCost.keyAt (p x)) t ∧
      ∀ world : X → Nat, (∀ x, world x≤m) → (trace (oracle m world) t).length ≤ k) ↔
    ((ids es).map (fun x => JointCost.price (p x))).sum ≤ k := by
  rw [optimum,total]
  have f : fee m (fun x => JointCost.keyAt (p x)) = fun x => JointCost.price (p x) := by
    funext x
    rw [fee,JointCost.support,JointCost.price]
  rw [f]

#print axioms optimum
#print axioms contract
end DirectSum
end Envelope
