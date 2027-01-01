import PeakTrail
namespace Envelope
namespace Rewire
namespace Incidence
variable {E F G R : Graph} {n k i j a b x y d c t l m B : Nat} {w : Word}
namespace Peak
variable {xs ys : Word}

theorem boxedLimit (h : Equal n R E) (g : Box (vis n) E (cutoff n+m)) : Limit n m E := by
  refine ⟨List.range' (cutoff n) m,by simp,?_⟩
  rintro x ⟨i,p,j,q,e,f⟩
  have l := inRange (g.2 _ _ e).2 (covered h p q e f).2
  simpa using l

theorem fromTrack {P : Graph → Prop} (h : Equal n R E)
    (w : Track (vis n) (cutoff n+m) P E F) : Trail n m E F := by
  induction w with
  | stay a _ => exact .stay (boxedLimit h a)
  | move a b _ _ o s =>
    have e := h.trans (sameMarks (future o (cut a) (cut b) s))
    exact .move (boxedLimit h a) (boxedLimit e b) o
      ((full (cut a) (cut b) (units _ _) (units _ _)).mp s)
  | join p _ u v => exact .join (u h) (v (h.trans (sameMarks (forget p))))

theorem feasible (n : Nat) (R : Graph) : Trail n (2*n) (start n R) (finish n R) := by
  have w := rowsOfEdges (Incidence.feasible n R)
  rw [show base n+n=cutoff n+2*n by unfold base cutoff;omega] at w
  exact fromTrack rfl w

theorem endpoint (n : Nat) (R : Graph) :
    Limit n n (start n R) ∧ Limit n n (finish n R) := by
  have e : base n=cutoff n+n := by unfold base cutoff;omega
  have h := chain (feasible n R)
  exact ⟨boxedLimit (R:=R) rfl (by rw [← e];exact boxed ..),
    boxedLimit (sameMarks h) (by rw [← e];exact boxed ..)⟩

#print axioms feasible
#print axioms endpoint
end Peak
end Incidence
end Rewire
end Envelope
