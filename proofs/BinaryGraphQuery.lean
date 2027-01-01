import BinaryFree
namespace Envelope
namespace BinaryQuery
open Copies Cells Pricing SignedFace
variable {m a j x y z i k n : Nat} {w s u v : Word}
open QueryDAG

def right (m a j : Nat) := j=Scalar.B m ∨ (j=a ∧ j≤m)
instance (m a j) : Decidable (right m a j) := by unfold right;infer_instance

def fee (m a x j : Nat) :=
  if right m a j then (if x=0 then 2 else 1) else (if x=0 then 1 else 2)
def sees (m x j : Nat) := vis m x ∧ Scalar.avail m (source m x) j
def data (m a : Nat) : Row := fun x c n =>
  vis m x ∧ ((c=x ∧ n=0) ∨ (c=hub m x ∧ n=1) ∨
    ∃ j, sees m x j ∧ c=sink m j ∧ n=fee m a (source m x) j)

inductive Arc (m a : Nat) : Nat → Nat → Prop where
  | gate {x : Nat} : vis m x → Arc m a x (hub m x)
  | short {x j : Nat} : sees m x j → fee m a (source m x) j=1 → Arc m a x (sink m j)
  | long {x j : Nat} : sees m x j → fee m a (source m x) j=2 → Arc m a (hub m x) (sink m j)

def level (m x : Nat) := if x<N m then 0 else if x<2*N m then 1 else 2

theorem order (e : Arc m a x y) : x<y ∧ y<4*N m ∧ level m x < level m y := by
  cases e <;> simp only [sees,Scalar.avail,Scalar.A,Scalar.B,Scalar.privateID,
    vis,level,hub,sink,N] at * <;> grind

inductive Walk (m a x : Nat) : Nat → Nat → Prop where
  | start : Walk m a x x 0
  | step {y z k : Nat} : Walk m a x y k → Arc m a y z → Walk m a x z (k+1)

theorem short (h : Walk m a x y n) : n ≤ 2 := by
  have b : n ≤ level m y := by
    induction h with
    | start => exact Nat.zero_le _
    | step _ e ih => have := (order e).2.2;omega
  unfold level at b
  grind

theorem paths : data m a x y n ↔ vis m x ∧ Walk m a x y n := by
  constructor
  · intro h
    refine ⟨h.1,?_⟩
    rcases h with ⟨l,⟨rfl,rfl⟩|⟨rfl,rfl⟩|⟨j,f,rfl,rfl⟩⟩
    · exact .start
    · exact .step .start (.gate l)
    have t : fee m a (source m x) j=1 ∨ fee m a (source m x) j=2 := by unfold fee;grind
    rcases t with z|z
    · rw [z];exact .step .start (.short f z)
    rw [z];exact .step (.step .start (.gate l)) (.long f z)
  rintro ⟨l,t⟩
  induction t with
  | start => exact ⟨l,.inl ⟨rfl,rfl⟩⟩
  | step _ e ih =>
    cases e <;> simp only [data,sees,vis,hub,sink] at * <;> grind

theorem unit (m a) : UnitRows (vis m) (data m a) := by
  constructor
  · exact fun _ h => ⟨h,.inl ⟨rfl,rfl⟩⟩
  intro x j t
  unfold data fee at t
  grind

#print axioms paths
#print axioms short
end BinaryQuery
end Envelope
