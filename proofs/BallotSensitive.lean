import BallotClash
namespace Envelope
namespace Ballot
open Prune Leaves Attached Routed
variable {I : Nat → Prop} {H G : Row} {B K s a x y z c n k m T : Nat} {w : Word} {E : Extension}

theorem sensitive (h : Bound I H B) :
    (¬agrees (lead I B) (trail I B) H H) ↔ ∃ x c n, H x c n := by
  constructor
  · intro d
    apply Classical.byContradiction
    intro no
    apply d
    intro q
    have impossible : ∀ p : Policy I B, ¬ sees p H q := by
      rintro p ⟨_,t,_⟩
      have a := q.val.good
      have f : ¬q.val.extension.fresh q.val.target :=
        fun z => Nat.not_lt_of_ge (a.late _ z) q.val.small
      obtain ⟨v,_,_,_,l,_,u,_⟩ := splitSum (sep h a.late) f t
      cases v with
      | nil => have := a.many;simp at l;omega
      | cons x xs =>
        obtain ⟨n,_,r,_,_⟩ := u
        exact no ⟨x,_,n,r⟩
    exact iff_of_false (impossible _) (impossible _)
  rintro ⟨x,c,n,v⟩
  have e : Sum H [x,x] c (n+n) :=
    ⟨n,n,v,⟨n,0,v,rfl,by omega⟩,rfl⟩
  obtain ⟨_,_,u⟩ := attain e
  have i := (h.row _ _ _ v).1
  exact clash h i (by simp [Over,i]) (by simp) u

#print axioms sensitive
end Ballot
end Envelope
