import LossOptimum
namespace Envelope
namespace Guaranteed
open FixedLoss PairOracle
variable {Q R : Type} {m a b i j n k : Nat} {ps : List Pair} {xs : Word}

def Identifies (m : Nat) (f : Nat → Q → R) (qs : List Q) :=
  ∃ decode : List (Option R) → Nat, ∀ a, Scalar.privateID m a →
    ∀ w, Seen (f a) qs w 1 → decode w=a

def Separated (m : Nat) (f : Nat → Q → R) (qs : List Q) :=
  ∀ a, Scalar.privateID m a → ∀ b, Scalar.privateID m b → a≠b → 2 ≤ gap (f a) (f b) qs

theorem distance (f : Nat → Q → R) (qs : List Q) :
    Identifies m f qs ↔ Separated m f qs := by
  constructor
  · rintro ⟨dec,h⟩ a u b v d
    apply Nat.lt_of_not_ge
    intro le
    obtain ⟨w,r,t⟩ := hide le
    exact d ((h a u w r).symm.trans (h b v w t))
  intro h
  classical
  let possible := fun (w : List (Option R)) a => Scalar.privateID m a ∧ Seen (f a) qs w 1
  refine ⟨fun w => if z : ∃ a, possible w a then z.choose else 0,fun a u w g => ?_⟩
  have z : ∃ a, possible w a := ⟨a,u,g⟩
  simp only [dite_eq_left z]
  obtain ⟨t,r⟩ := z.choose_spec
  exact Classical.byContradiction fun d => Nat.not_lt_of_ge (close r g) (h _ t a u d)

theorem translated {S T : Type} (d : Adapter Q R S T)
    (f : Nat → Q → R) (g : Nat → S → T)
    (h : ∀ a ≤ m, ∀ q, d.recover q (g a (d.question q))=f a q)
    {qs : List Q} (z : Separated m f qs) :
    Separated m g (qs.map d.question) := by
  intro a u b v p
  refine Nat.le_trans (z a u b v p) ?_
  clear z
  induction qs with
  | nil => exact Nat.le_refl _
  | cons q qs ih =>
    rw [List.map_cons,gap,gap]
    have t : g a (d.question q)=g b (d.question q) → f a q=f b q := by
      intro e
      rw [← h a u.2 q,← h b v.2 q,e]
    grind

#print axioms distance
end Guaranteed
end Envelope
