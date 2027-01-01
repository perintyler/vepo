import HyperedgeRows
namespace Envelope
namespace Hyperedge
open FixedLoss PairOracle
variable {Q R X : Type} {f : Nat → Q → R} {A : Nat → X → Prop}
  {S T : Nat → Prop} {m e k i j : Nat} {ps : List Pair} {xs : Word}
open Conflicts
def omitted (m : Nat) (xs : Word) (i : Nat) := Scalar.privateID m i ∧ i∉xs
def extend (m : Nat) (xs : Word) (i j x : Nat) := omitted m xs x ∨ x=i ∨ x=j

def double (m : Nat) (A : Nat → X → Prop) (xs : Word) (i : Nat) :=
  ¬Compatible A (extend m xs i i)

def relation (m : Nat) (A : Nat → X → Prop) (xs : Word) (i j : Nat) :=
  i≠j ∧ ¬Compatible A (extend m xs i j)

def Feasible (m : Nat) (A : Nat → X → Prop) (k : Nat) :=
  (∀ i, Scalar.privateID m i → ∃ y, A i y) ∧
  ∃ xs : Word, xs.Nodup ∧ Classes.Inside m xs ∧ Compatible A (omitted m xs) ∧
    ∃ l, Plan (relation m A xs) (double m A xs) xs l ∧ l≤k

def Miss (U : Nat → Prop) (ps : List Pair) := ∀ i, U i → hits i ps=0

theorem miss {p : Pair} (h : Miss S (p::ps)) :
    Miss S ps ∧ ¬S p.1 ∧ ¬S p.2 := by
  obtain ⟨x,y⟩ := p
  have w (i) (u : S i) := h i u
  simp only [hits] at w
  refine ⟨fun i t => ?_,?_,?_⟩
  · have := w i t;omega
  · intro t;have := w x t;simp at this
  intro t;have := w y t;simp at this

theorem zeroRows (h : Miss S ps) : rows S ps=0 := by
  induction ps with
  | nil => rfl
  | cons p ps ih =>
    obtain ⟨a,b,c⟩ := miss h
    rw [rows,ih a,ite_eq_right (by grind)]

theorem plusOne (h : Miss (omitted m xs) ps) :
    rows (extend m xs i i) ps = hits i ps := by
  induction ps with
  | nil => rfl
  | cons p ps ih =>
    obtain ⟨x,y⟩ := p
    obtain ⟨a,b,c⟩ := miss h
    rw [rows,hits,ih a]
    simp only [extend,b,c,false_or,or_self]
    grind

theorem plusTwo (h : Miss (omitted m xs) ps)
    (v : Scalar.privateID m i) (w : Scalar.privateID m j) (z : i≠j) :
    rows (extend m xs i j) ps ≤ gap (oracle m i) (oracle m j) ps := by
  induction ps with
  | nil => exact Nat.le_refl _
  | cons p ps ih =>
    obtain ⟨a,b,c⟩ := miss h
    have r := ih a
    have l : extend m xs i j p.1 ∨ extend m xs i j p.2 → oracle m i p≠oracle m j p := by
      intro u
      by_cases t : i=p.1 ∨ i=p.2
      · exact apart p v z t
      exact Ne.symm (apart p w (Ne.symm z) (by unfold extend at *;grind))
    rw [rows,gap]
    split <;> split <;> grind

#print axioms plusTwo
end Hyperedge
end Envelope
