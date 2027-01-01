import RelativeLower
namespace Envelope
namespace Hyperedge
open FixedLoss PairOracle
variable {Q R X : Type} {f : Nat → Q → R} {A : Nat → X → Prop}
  {S T : Nat → Prop} {m e k i j : Nat} {ps : List Pair} {xs : Word}

theorem inside (p : S i) (ps : List Pair) : hits i ps ≤ rows S ps := by
  induction ps with
  | nil => exact Nat.le_refl _
  | cons x ps ih =>
    obtain ⟨a,b⟩ := x
    rw [hits,rows]
    simp only
    grind

theorem compare (a : S i) (b : S j) (f : Nat → Q → R) (qs : List Q) :
    gap (f i) (f j) qs ≤ count f S qs := by
  induction qs with
  | nil => exact Nat.le_refl _
  | cons q qs ih =>
    have u : Constant f S q → f i q=f j q := fun h => h i a j b
    rw [gap,count];split <;> split <;> grind

theorem onePair (z : rows S ps≤1) :
    ∃ p : Pair, ∀ i, S i → 0<hits i ps → i=p.1 ∨ i=p.2 := by
  induction ps with
  | nil => exact ⟨(0,0),fun _ _ h => False.elim (Nat.lt_irrefl _ h)⟩
  | cons p ps ih =>
    obtain ⟨a,b⟩ := p
    rw [rows] at z
    split at z
    · refine ⟨(a,b),fun i t u => ?_⟩
      have := inside t ps
      rw [hits] at u
      simp only
      split at u <;> grind
    obtain ⟨q,g⟩ := ih (by omega)
    refine ⟨q,fun i t u => g _ t ?_⟩
    rw [hits] at u
    simp only at *
    grind

theorem few (z : rows S ps≤1) (c : Cover xs 1 ps) (a : S i) (v : i∈xs)
    (b : S j) (w : j∈xs) (e : i≠j) :
    ∀ x, S x → x∈xs → x=i ∨ x=j := by
  obtain ⟨p,h⟩ := onePair z
  have x := h _ a (c _ v)
  have y := h _ b (c _ w)
  intro r t u
  have := h _ t (c _ u)
  grind

#print axioms few
end Hyperedge
end Envelope
