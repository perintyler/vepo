import BagChoice
namespace Obstructions
open Resident

variable {Q : Type} {D : Q → Q → Prop} {A : Q → Nat → Prop}
  {k : Nat} {t : Q → Nat}

def Plan (D : Q → Q → Prop) (A : Q → Nat → Prop) (k : Nat) (t : Q → Nat) :=
  (∀ p q, D p q → t p ≤ t q) ∧ ∀ q, t q < k ∧ A q (t q)

def Chain (D : Q → Q → Prop) (k : Nat) (x : Nat → Q) :=
  ∀ i j, i ≤ j → j < k → D (x i) (x j)

def Refutes (D : Q → Q → Prop) (A : Q → Nat → Prop) (k : Nat) (x : Nat → Q) :=
  Chain D k x ∧ ∀ i, i < k → ¬ A (x i) i

/-- After the first i slots, q has to wait for a later slot. -/
def Waits (D : Q → Q → Prop) (A : Q → Nat → Prop) : Nat → Q → Prop
  | 0, _ => True
  | i+1, q => ∃ p, D p q ∧ Waits D A i p ∧ ¬ A p i

theorem up (o : Order D) {p q : Q} (d : D p q) (w : Waits D A k p) :
    Waits D A k q := by
  cases k with
  | zero => trivial
  | succ i =>
    obtain ⟨r,l,h⟩ := w
    exact ⟨r,o.2 r p q l d,h⟩

theorem nested (o : Order D) {q : Q} (w : Waits D A (k+1) q) :
    Waits D A k q := by
  obtain ⟨p,d,h,_⟩ := w
  exact up o d h

theorem lower (p : Plan D A k t) {q : Q} {i : Nat} (w : Waits D A i q) : i ≤ t q := by
  induction i generalizing q with
  | zero => omega
  | succ i ih =>
    obtain ⟨r,d,h,b⟩ := w
    have lt := ih h
    have ne : t r ≠ i := fun e => b (e ▸ (p.2 r).2)
    have := p.1 r q d
    omega

theorem first (o : Order D) (done : ∀ q, ¬ Waits D A k q) :
    ∃ t, Plan D A k t ∧ (∀ q, Waits D A (t q) q) ∧
      ∀ u, Plan D A k u → ∀ q, t q ≤ u q := by
  have ex (q : Q) := greatestNat (P:=fun i => Waits D A i q) (n:=k)
    ⟨0,Nat.zero_le _,by trivial⟩
  let t q := Classical.choose (ex q)
  have spec (q : Q) : (t q ≤ k ∧ Waits D A (t q) q) ∧
      ∀ i, i ≤ k → Waits D A i q → i ≤ t q := Classical.choose_spec (ex q)
  have w (q : Q) := (spec q).1.2
  refine ⟨t,⟨fun p q d => (spec q).2 _ (spec p).1.1 (up o d (w p)),?_⟩,
    w,fun _ p q => lower p (w q)⟩
  intro q
  have le := (spec q).1.1
  have ne : t q ≠ k := fun e => done q (e ▸ w q)
  refine ⟨by omega,Classical.byContradiction fun no => ?_⟩
  have := (spec q).2 (t q+1) (by omega) ⟨q,o.1 q,w q,no⟩
  omega

theorem feasible (o : Order D) :
    (∃ t, Plan D A k t) ↔ ∀ q, ¬ Waits D A k q := by
  constructor
  · rintro ⟨t,p⟩ q w
    exact Nat.not_le.mpr (p.2 q).1 (lower p w)
  · intro h
    obtain ⟨t,p,_⟩ := first o h
    exact ⟨t,p⟩

#print axioms first
#print axioms feasible
end Obstructions
