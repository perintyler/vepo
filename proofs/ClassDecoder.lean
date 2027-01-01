import GuaranteedOptimum
namespace Envelope
namespace Classes
open PairOracle FixedLoss
variable {Q R α : Type} {m a b i j k n : Nat} {ps : List Pair} {xs ys : Word} {F : Nat → α}

def Identifies (m : Nat) (f : Nat → Q → R) (F : Nat → α) (qs : List Q) :=
  ∃ decode : List (Option R) → α, ∀ a, Scalar.privateID m a →
    ∀ w, Seen (f a) qs w 1 → decode w=F a

def Separated (m : Nat) (f : Nat → Q → R) (F : Nat → α) (qs : List Q) :=
  ∀ a, Scalar.privateID m a → ∀ b, Scalar.privateID m b → F a≠F b → 2 ≤ gap (f a) (f b) qs

theorem distance (f : Nat → Q → R) (qs : List Q) :
    Identifies m f F qs ↔ Separated m f F qs := by
  constructor
  · rintro ⟨dec,h⟩ a u b v d
    apply Nat.lt_of_not_ge
    intro le
    obtain ⟨w,r,t⟩ := hide le
    exact d ((h a u w r).symm.trans (h b v w t))
  intro h
  classical
  let possible := fun (w : List (Option R)) a => Scalar.privateID m a ∧ Seen (f a) qs w 1
  refine ⟨fun w => if z : ∃ a, possible w a then F z.choose else F 0,fun a u w g => ?_⟩
  have z : ∃ a, possible w a := ⟨a,u,g⟩
  simp only [dite_eq_left z]
  obtain ⟨t,r⟩ := z.choose_spec
  exact Classical.byContradiction fun d => Nat.not_lt_of_ge (close r g) (h _ t a u d)

theorem translated {S T : Type} (d : Adapter Q R S T)
    (f : Nat → Q → R) (g : Nat → S → T)
    (h : ∀ a ≤ m, ∀ q, d.recover q (g a (d.question q))=f a q)
    {qs : List Q} (z : Separated m f F qs) :
    Separated m g F (qs.map d.question) := by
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
end Classes
end Envelope
