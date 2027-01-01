import LossDecoder
namespace Envelope
namespace FixedLoss
open PairOracle
variable {Q R α : Type} {k e m a b i j n : Nat} {F : Nat → α}

def hits (i : Nat) : List Pair → Nat
  | [] => 0
  | (x,y)::ps => hits i ps + if i=x ∨ i=y then 1 else 0

def Cover (xs : Word) (n : Nat) (ps : List Pair) := ∀ i ∈ xs, n ≤ hits i ps

theorem add (i : Nat) (ps qs : List Pair) :
    hits i (ps++qs) = hits i ps + hits i qs := by
  induction ps with
  | nil => simp [hits]
  | cons p ps ih => rw [List.cons_append,hits,hits,ih];omega

theorem lower (ps : List Pair) :
    gap (oracle m 0) (oracle m i) ps ≤ hits i ps := by
  induction ps with
  | nil => exact Nat.le_refl _
  | cons p ps ih =>
    obtain ⟨x,y⟩ := p
    rw [gap,hits]
    have u : ¬(i=x ∨ i=y) → oracle m 0 (x,y) = oracle m i (x,y) := by
      intro z
      simp [oracle,bit]
      grind
    split <;> split <;> grind

theorem upper (ps : List Pair) (h : Scalar.privateID m i) (z : i≠j) :
    hits i ps ≤ gap (oracle m i) (oracle m j) ps := by
  induction ps with
  | nil => exact Nat.le_refl _
  | cons p ps ih =>
    obtain ⟨x,y⟩ := p
    rw [gap,hits]
    have u : i=x ∨ i=y → oracle m i (x,y) ≠ oracle m j (x,y) := by
      obtain ⟨t,g⟩ := h
      rintro (rfl|rfl) <;> simp [oracle,bit,t,g,Ne.symm z]
    split <;> split <;> grind

theorem gapSymm (f g : Q → R) (qs : List Q) : gap f g qs = gap g f qs := by
  induction qs with
  | nil => rfl
  | cons q qs ih => rw [gap,gap,ih];grind

theorem covered (ps : List Pair) :
    Apart m (oracle m) F n ps ↔ Cover (Target.active m F) n ps := by
  constructor
  · intro h i t
    obtain ⟨u,z⟩ := Target.membership.mp t
    exact Nat.le_trans (h 0 (Nat.zero_le _) i u.2 (Ne.symm z)) (lower ps)
  intro h x u y v z
  have neq : x≠y := by rintro rfl;contradiction
  by_cases t : F x=F 0
  · have g : F y≠F 0 := by grind
    have b : Scalar.privateID m y := ⟨Nat.pos_of_ne_zero (by grind),v⟩
    rw [gapSymm]
    exact Nat.le_trans (h _ (Target.membership.mpr ⟨b,g⟩)) (upper ps b (Ne.symm neq))
  have b : Scalar.privateID m x := ⟨Nat.pos_of_ne_zero (by grind),u⟩
  exact Nat.le_trans (h _ (Target.membership.mpr ⟨b,t⟩)) (upper ps b neq)

#print axioms covered
end FixedLoss
end Envelope
