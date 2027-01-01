import HyperedgeDecoder
namespace Envelope
namespace Hyperedge
open FixedLoss PairOracle
variable {Q R X : Type} {f : Nat → Q → R} {A : Nat → X → Prop}
  {S T : Nat → Prop} {m e k i j : Nat} {ps : List Pair} {xs : Word}

def Several (S : Nat → Prop) := ∃ i, S i ∧ ∃ j, S j ∧ i≠j

open Classical in
noncomputable def rows (S : Nat → Prop) : List Pair → Nat
  | [] => 0
  | p::ps => rows S ps + if S p.1 ∨ S p.2 then 1 else 0

theorem apart (p : Pair) (a : Scalar.privateID m i) (u : i≠j)
    (v : i=p.1 ∨ i=p.2) : oracle m i p ≠ oracle m j p := by
  have h := upper [p] a u
  obtain ⟨x,y⟩ := p
  rw [hits,hits,gap,gap] at h
  simp only at v
  grind

theorem variation (p : Pair) (a : Private m S) (u : Several S) :
    Constant (oracle m) S p ↔ ¬(S p.1 ∨ S p.2) := by
  constructor
  · intro t w
    have g : ∃ i, S i ∧ (i=p.1 ∨ i=p.2) := by
      rcases w with b|b
      · exact ⟨_,b,.inl rfl⟩
      exact ⟨_,b,.inr rfl⟩
    obtain ⟨i,h,r⟩ := g
    obtain ⟨x,b,y,c,z⟩ := u
    by_cases e : i=x
    · exact apart p (a i h) (by grind : i≠y) r (t i h y c)
    exact apart p (a i h) e r (t i h x b)
  intro v i b j c
  have z : i≠p.1 ∧ i≠p.2 ∧ j≠p.1 ∧ j≠p.2 := by grind
  simp [oracle,bit,z.1,z.2.1,z.2.2.1,z.2.2.2]

theorem exactly (a : Private m S) (u : Several S) (ps : List Pair) :
    count (oracle m) S ps=rows S ps := by
  induction ps with
  | nil => rfl
  | cons p ps ih =>
    rw [count,rows,ih]
    have := variation p a u
    split <;> split <;> grind

theorem atMost (m : Nat) (S : Nat → Prop) (ps : List Pair) :
    count (oracle m) S ps ≤ rows S ps := by
  induction ps with
  | nil => exact Nat.zero_le _
  | cons p ps ih =>
    have c : ¬(S p.1 ∨ S p.2) → Constant (oracle m) S p := by
      intro v i b j d
      have z : i≠p.1 ∧ i≠p.2 ∧ j≠p.1 ∧ j≠p.2 := by grind
      simp [oracle,bit,z.1,z.2.1,z.2.2.1,z.2.2.2]
    rw [count,rows];split <;> split <;> grind

#print axioms exactly
end Hyperedge
end Envelope
