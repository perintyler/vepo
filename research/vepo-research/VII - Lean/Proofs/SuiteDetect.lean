import SuiteInspect
namespace Envelope
namespace Conformance
open AuditWalk Interval Copies Residual
variable {lo mid hi : Edges} {H G : Row} {I : Nat → Prop} {B x c n T : Nat} {ids w : Word} {f : Book}

variable {r : Test}

theorem upward (b : Reference (visible ids) (expose ids hi) r)
    (l : lo ⊆ mid) (u : mid ⊆ hi) (p : Pass (expose ids lo) r) :
    Pass (expose ids mid) r := by
  have t := (passLaw (H:=expose ids lo) (fun _ _ _ e => ⟨e.1,more (l.trans u) e.2⟩) b).mp p
  apply (passLaw (fun _ _ _ e => ⟨e.1,more u e.2⟩) b).mpr
  exact fun x m => ⟨(t x m).1,more l (t x m).2⟩

theorem detects (e : inspect lo hi ids f=some (some r)) (T : Nat) :
    ∃ q : Request ids f, Ballot.Later T q ∧
      (∀ p : Policy ids f, Ballot.sees p (expose ids hi) q.val) ∧
      ∀ es, es ⊆ lo → ∀ p : Policy ids f, ¬Ballot.sees p (expose ids es) q.val := by
  obtain ⟨a,h,m,t⟩ := failure e
  have b : Bound (visible ids) (expose ids hi) (cut ids f f) := bounded h (.inl rfl)
  have v := (member h m).1
  obtain ⟨q,y,d⟩ := realizeTest b v T
  refine ⟨q,y,fun p => (d _ b p).mpr ⟨_,v.2.2,Nat.le_refl _⟩,?_⟩
  intro es i p g
  exact t (upward v i a ((d _ (subBound b (i.trans a)) p).mp g))

#print axioms upward
#print axioms detects
end Conformance
end Envelope
