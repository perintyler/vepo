import RankedShape
namespace Envelope
namespace RankedFork
open AuditWalk Leaves
variable {I : Nat → Prop} {ids w xs : Word} {a b i j x y c n m B d k e T : Nat} {E : Extension}

variable {P Q : Nat → Prop}
theorem uncross (p : Shape I B P) (q : Shape I B Q)
    (u : World I B a) (v : World I B b) (z : World I B i) (w : World I B j)
    (r : ¬(P a ↔ P b)) (s : ¬(P i ↔ P j)) (t : Q a ↔ Q b) (f : Q i ↔ Q j) :
    Q a ↔ Q i := by
  rcases p with p|p|⟨h,_,p⟩|⟨h,_,p⟩
  · exact (r (iff_of_false (p _ u) (p _ v))).elim
  · exact (r (iff_of_true (p _ u) (p _ v))).elim
  · rw [p _ u,p _ v] at r
    rw [p _ z,p _ w] at s
    grind
  rw [p _ u,p _ v] at r
  rw [p _ z,p _ w] at s
  rcases q with q|q|⟨m,_,q⟩|⟨m,_,q⟩
  · exact iff_of_false (q _ u) (q _ z)
  · exact iff_of_true (q _ u) (q _ z)
  · rw [q _ u,q _ v] at t
    rw [q _ z,q _ w] at f
    rw [q _ u,q _ z]
    omega
  rw [q _ u,q _ v] at t
  rw [q _ z,q _ w] at f
  rw [q _ u,q _ z]
  omega

variable {α : Type} {f : Nat → α → Bool}

def Compatible (xs : Word) (f : Nat → α → Bool) :=
  ∀ q t, ∀ a∈xs, ∀ b∈xs, ∀ i∈xs, ∀ j∈xs, f a q≠f b q → f i q≠f j q →
    f a t=f b t → f i t=f j t → f a t=f i t

theorem compatible (h : Below I B) (p : Policies I B) (g : ∀ i∈xs, World I B i) :
    Compatible xs (bit p) := by
  intro q t a u b v i z j w r s d e
  rw [Ne,Bool.eq_iff_iff] at r s
  rw [Bool.eq_iff_iff] at d e ⊢
  exact uncross (classified h p q) (classified h p t) (g _ u) (g _ v) (g _ z) (g _ w) r s d e

#print axioms uncross
#print axioms compatible
end RankedFork
end Envelope
