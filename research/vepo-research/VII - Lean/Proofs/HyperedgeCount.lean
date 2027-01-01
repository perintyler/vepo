import CoverObstruction
namespace Envelope
namespace Hyperedge
open FixedLoss PairOracle
variable {Q R X : Type} {f : Nat → Q → R} {A : Nat → X → Prop}
  {S T : Nat → Prop} {m e k i j : Nat} {ps : List Pair} {xs : Word}

def Constant (f : Nat → Q → R) (S : Nat → Prop) (q : Q) :=
  ∀ i, S i → ∀ j, S j → f i q=f j q

open Classical in
noncomputable def count (f : Nat → Q → R) (S : Nat → Prop) : List Q → Nat
  | [] => 0
  | q::qs => count f S qs + if Constant f S q then 0 else 1

def Private (m : Nat) (S : Nat → Prop) := ∀ i, S i → Scalar.privateID m i
def Compatible (A : Nat → X → Prop) (S : Nat → Prop) := ∃ x, ∀ i, S i → A i x
def Valid (m : Nat) (A : Nat → X → Prop) (f : Nat → Q → R) (qs : List Q) (e : Nat) :=
  ∃ d : List (Option R) → X, ∀ i, Scalar.privateID m i →
    ∀ w, Seen (f i) qs w e → A i (d w)
def Criterion (m : Nat) (A : Nat → X → Prop) (f : Nat → Q → R) (qs : List Q) (e : Nat) :=
  ∀ S, Private m S → count f S qs ≤ e → Compatible A S

theorem conceal {qs : List Q} (h : count f S qs ≤ e) :
    ∃ w, ∀ i, S i → Seen (f i) qs w e := by
  induction qs generalizing e with
  | nil => exact ⟨[],fun _ _ => .nil⟩
  | cons q qs ih =>
    rw [count] at h
    by_cases v : ∃ i, S i
    · obtain ⟨i,p⟩ := v
      split at h
      · rename_i u
        obtain ⟨w,g⟩ := ih (by omega : count f S qs≤e)
        exact ⟨some (f i q)::w,fun j t => .ok (u i p j t) (g j t)⟩
      cases e with
      | zero => omega
      | succ e =>
        obtain ⟨w,g⟩ := ih (by omega : count f S qs≤e)
        exact ⟨none::w,fun j t => .lost (g j t)⟩
    exact ⟨[],fun j t => False.elim (v ⟨j,t⟩)⟩

theorem costZero {qs : List Q} (v : ∀ q, Constant f S q) : count f S qs=0 := by
  induction qs with
  | nil => rfl
  | cons q qs ih => rw [count,ite_eq_left (v q),ih]

theorem bound {qs : List Q} {w : List (Option R)} (h : ∀ i, S i → Seen (f i) qs w e) :
    count f S qs ≤ e := by
  by_cases v : ∃ i, S i
  · obtain ⟨i,p⟩ := v
    induction qs generalizing w e with
    | nil => exact Nat.zero_le _
    | cons q qs ih =>
      have y := h i p
      cases y with
      | @ok _ _ w e r _ _ =>
        have z (j) (t : S j) : r=f j q ∧ Seen (f j) qs w e := by
          cases h j t with
          | ok a b => exact ⟨a,b⟩
        have c : Constant f S q := fun a l b u => (z a l).1.symm.trans (z b u).1
        rw [count,ite_eq_left c,Nat.add_zero]
        exact ih (fun j t => (z j t).2)
      | @lost _ _ w e _ =>
        have z (j) (t : S j) : Seen (f j) qs w e := by
          cases h j t with
          | lost a => exact a
        have := ih z
        rw [count];split <;> omega
  rw [costZero (fun _ i t => False.elim (v ⟨i,t⟩))]
  exact Nat.zero_le _

#print axioms bound
end Hyperedge
end Envelope
