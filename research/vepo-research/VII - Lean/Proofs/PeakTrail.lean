import PeakCapacity
namespace Envelope
namespace Rewire
namespace Incidence
variable {E F G R : Graph} {n k i j a b x y d c t l m B : Nat} {w : Word}
namespace Peak
variable {xs ys : Word}

inductive Trail (n m : Nat) : Graph → Graph → Prop
  | stay {E : Graph} : Limit n m E → Trail n m E E
  | move {E F : Graph} {y : Nat} : Limit n m E → Limit n m F → One E F y →
      Pure (vis n) (row (vis n) E) (row (vis n) F) → Trail n m E F
  | join {E F G : Graph} : Trail n m E F → Trail n m F G → Trail n m E G

theorem chain (p : Trail n m E F) : Chain (vis n) E F := by
  induction p with
  | stay => exact .refl _
  | move _ _ o h => exact .step o h
  | join _ _ a b => exact .join a b

theorem threshold (r : Thin n R) (h : Equal n R E)
    (w : Trail n m E F) (a : (lost n E).length≤k) (b : k≤(lost n F).length) :
    ∃ G, Limit n m G ∧ Equal n R G ∧ (lost n G).length=k := by
  induction w with
  | stay l => exact ⟨_,l,h,Nat.le_antisymm a b⟩
  | @move E F y l t o s =>
    by_cases e : (lost n E).length=k
    · exact ⟨_,l,h,e⟩
    have := grow r h o
    exact ⟨_,t,h.trans (sameMarks (.step o s)),by omega⟩
  | @join E G F p _ u v =>
    rcases Nat.le_total k (lost n G).length with z|z
    · exact u h a z
    exact v (h.trans (sameMarks (chain p))) z b

theorem bound (r : Thin n R) (g : Degree n d R) (a : 2≤d) (b : d≤n)
    (w : Trail n m (start n R) (finish n R)) : 2*n+d*(d-1) ≤ 2*m := by
  obtain ⟨G,l,h,t⟩ := threshold (k:=d) r rfl w (by rw [beginCount g a];omega)
    (by rw [endCount];exact b)
  have lower : 1*d≤d*d := Nat.mul_le_mul_right d (by omega)
  rw [Nat.one_mul] at lower
  have e := expansion r g (nodup n G) (fun _ m => (mem.mp m).1)
  have z := capacity r h l
  rw [t] at e z
  rw [Nat.mul_sub,Nat.mul_one]
  rw [Nat.mul_add,Nat.mul_one,Nat.mul_left_comm] at e
  omega

#print axioms bound
end Peak
end Incidence
end Rewire
end Envelope
