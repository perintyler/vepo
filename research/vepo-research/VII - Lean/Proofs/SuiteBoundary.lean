import SuiteDetect
namespace Envelope
namespace Conformance
open AuditWalk Interval Copies Residual
variable {lo mid hi : Edges} {H G : Row} {I : Nat → Prop} {B x c n T : Nat} {ids w : Word} {f : Book}

def missing (hi lo : Edges) := hi.filter fun e => decide (e∉lo)

theorem grow (l : lo ⊆ mid) (u : mid ⊆ hi)
    (e : (missing hi lo).length ≤ (missing hi mid).length) : mid ⊆ lo := by
  have v : (missing hi lo).filter (fun e => decide (e∉mid))=missing hi mid := by
    unfold missing
    rw [List.filter_filter]
    apply List.filter_congr
    intro z _
    by_cases p : z∈lo
    · simp [p,l p]
    simp [p]
  have s : (missing hi mid).Sublist (missing hi lo) := v ▸ List.filter_sublist
  have t := s.eq_of_length_le e
  intro z p
  apply Classical.byContradiction
  intro a
  have y : z∈missing hi lo := List.mem_filter.mpr ⟨u p,decide_eq_true a⟩
  rw [←t] at y
  exact (of_decide_eq_true (List.mem_filter.mp y).2) p

def Boundary (ids : Word) (hi lo : Edges) :=
  lo ⊆ hi ∧ ¬Equivalent ids lo hi ∧
    ∀ mid, Between lo hi mid → ¬Equivalent ids mid hi → mid ⊆ lo

theorem extend (a : lo ⊆ hi) (b : ¬Equivalent ids lo hi) :
    ∃ mid, lo ⊆ mid ∧ Boundary ids hi mid := by
  let P := fun k => ∃ mid, Between lo hi mid ∧ ¬Equivalent ids mid hi ∧
    k=(missing hi mid).length
  obtain ⟨_,⟨mid,u,v,rfl⟩,t⟩ := least (show ∃ k, P k from
    ⟨_,lo,⟨List.Subset.refl _,a⟩,b,rfl⟩)
  exact ⟨mid,u.1,u.2,v,fun es i p => grow i.1 i.2
    (t _ ⟨es,⟨u.1.trans i.1,i.2⟩,p,rfl⟩)⟩

#print axioms extend
end Conformance
end Envelope
