import Envelope
namespace Envelope
namespace AuditWalk
abbrev Edges := List (Nat × Nat)
abbrev Labels := Nat → Option Nat
variable {es : Edges} {D : Labels} {x y z a b c n m k : Nat} {w : Word}

inductive Walk (es : Edges) (x : Nat) : Nat → Nat → Prop
  | start : Walk es x x 0
  | step {y z m : Nat} : Walk es x y m → (y,z)∈es → Walk es x z (m+1)

def Accurate (es : Edges) (x : Nat) (D : Labels) :=
  ∀ y n, D y=some n ↔ Walk es x y n ∧ ∀ k, Walk es x y k → n≤k

def Closed (es : Edges) (D : Labels) := ∀ y z, (y,z)∈es →
  ∀ n, D y=some n → ∃ m, D z=some m ∧ m≤n+1

def Descent (es : Edges) (x : Nat) (D : Labels) := ∀ z n, D z=some n →
  z≠x → ∃ y m, (y,z)∈es ∧ D y=some m ∧ m<n

structure Local (es : Edges) (x : Nat) (D : Labels) : Prop where
  zero : D x=some 0
  closed : Closed es D
  down : Descent es x D

theorem bound (s : D x=some 0) (f : Closed es D) (p : Walk es x y k) :
    ∃ n, D y=some n ∧ n≤k := by
  induction p with
  | start => exact ⟨0,s,Nat.le_refl _⟩
  | step _ e ih =>
    obtain ⟨n,v,b⟩ := ih
    obtain ⟨m,z,u⟩ := f _ _ e _ v
    exact ⟨m,z,by omega⟩

theorem attain (l : Local es x D) (e : D y=some n) : Walk es x y n := by
  induction n using Nat.strongRecOn generalizing y with
  | ind n ih =>
    by_cases b : y=x
    · subst y
      rw [l.zero] at e
      cases e
      exact .start
    obtain ⟨z,m,a,v,t⟩ := l.down y n e b
    obtain ⟨k,f,u⟩ := l.closed _ _ a _ v
    rw [e] at f
    cases f
    rw [show n=m+1 by omega]
    exact .step (ih m t v) a

theorem sound (l : Local es x D) : Accurate es x D := by
  intro y n
  constructor
  · intro e
    refine ⟨attain l e, fun k p => ?_⟩
    obtain ⟨m,f,u⟩ := bound l.zero l.closed p
    rw [e] at f
    exact Option.some.inj f ▸ u
  rintro ⟨p,b⟩
  obtain ⟨k,f,u⟩ := bound l.zero l.closed p
  have := b k (attain l f)
  rwa [show n=k by omega]

#print axioms sound
end AuditWalk
end Envelope
