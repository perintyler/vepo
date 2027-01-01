import PeakSharp
namespace Envelope
namespace Rewire
namespace Incidence
variable {E F G R : Graph} {n k i j a b x y d c t l m B : Nat} {w : Word}
namespace Peak
variable {xs ys : Word}

open Plane

theorem labels (B q : Nat) (l : 0<q) :
    ∃ n E F, B<base n ∧ Box (vis n) E (base n) ∧ Box (vis n) F (base n) ∧
      Full n E ∧ Full n F ∧ DAG E ∧ DAG F ∧ Toggles (vis n) (base n+n) DAG E F ∧
      ∀ k (P : Graph → Prop), Track (vis n) (base n+k) P E F → q*n≤q*k+n := by
  obtain ⟨p,u,h⟩ := unbounded (B+(2*q)*(2*q))
  have a := size h
  refine ⟨p*p,_,_,by unfold base;omega,boxed _ _ false,boxed _ _ true,
    (ends h).1,(ends h).2,acyclic (bankForm (Nat.le_refl _)),acyclic (bankForm (Nat.le_refl _)),
    Incidence.feasible ..,?_⟩
  intro k P w
  rw [show base (p*p)+k=cutoff (p*p)+(p*p+k) by unfold base cutoff;omega] at w
  have z := fromTrack (R:=hits p) rfl w
  have t := peak (thin h) (degree h) h.1 (t:=2*q) (by omega) (by omega) z
  rw [Nat.mul_add] at t
  simp only [Nat.mul_assoc] at t ⊢
  omega

#print axioms labels
end Peak
end Incidence
end Rewire
end Envelope
