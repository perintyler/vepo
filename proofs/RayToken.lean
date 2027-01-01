import RayBill
namespace Envelope
namespace LiteralTest
namespace Rays
open Menus Winners Copies
variable {I : Nat → Prop} {H G : Row} {T U : Table} {i j n m c D : Nat} {ts : List Item}

inductive Token where
  | old (i : Nat)
  | pair (i j d : Nat)
  | tick (i : Nat)
  deriving DecidableEq, Repr

def price (T : Table) : Token → Nat → Price
  | .old i => T i
  | .pair i j d => quote T (.site ⟨i,0⟩ ⟨j,d⟩)
  | .tick i => fun c => some (if (close T i c).isSome then 0 else 1)

def short (T : Table) (D : Nat) :=
  ∀ i c k, T i c=some k → k≤D

theorem small (h : short T D) (e : close T i c=some n) : n≤D := by
  unfold close at e
  split at e
  · simp at e;omega
  exact h _ _ _ e

theorem step (h : short T D) (a : D≤n) :
    price T (.pair i j (n+1)) c=add (price T (.tick i) c) (price T (.pair i j n) c) := by
  simp only [price,quote,leg]
  cases e : close T i c with
  | none =>
    cases close T j c <;> simp [cheaper,add] <;> omega
  | some k =>
    have l := small h e
    cases close T j c <;> simp [cheaper,add] <;> omega

theorem assoc (a b c : Price) : add (add a b) c=add a (add b c) := by
  cases a <;> cases b <;> cases c <;> simp [add,Nat.add_assoc]

theorem comm (a b : Price) : add a b=add b a := by
  cases a <;> cases b <;> simp [add,Nat.add_comm]

theorem left (a b c : Price) : add a (add b c)=add b (add a c) := by
  rw [← assoc,comm a b,assoc]

theorem zero (a : Price) : add (some 0) a=a := by cases a <;> simp [add]

theorem firstAdd (f : Nat → Price) (n c : Nat) :
    first (fun d => add (some n) (f d)) c ↔ first f c := by
  have k (i m : Nat) : add (some n) (f i)=some m ↔ ∃ j, f i=some j ∧ m=n+j := by
    cases f i <;> simp [add] <;> omega
  constructor
  · rintro ⟨m,e,h⟩
    obtain ⟨j,t,rfl⟩ := (k c m).mp e
    refine ⟨_,t,?_⟩
    intro d l q
    have := h d _ ((k d _).mpr ⟨_,q,rfl⟩)
    unfold Before at *
    omega
  rintro ⟨m,e,h⟩
  refine ⟨_,(k _ _).mpr ⟨_,e,rfl⟩,?_⟩
  intro d j q
  obtain ⟨l,t,rfl⟩ := (k _ _).mp q
  have := h d _ t
  unfold Before at *
  omega

#print axioms step
end Rays
end LiteralTest
end Envelope
