import RelayStatus
namespace Envelope
namespace Routed
open Prune Leaves Attached
variable {I : Nat → Prop} {H G : Row} {B K s a x y z c n k m T : Nat} {w : Word} {E : Extension}

open Joint
abbrev Valid (I : Nat → Prop) (B : Nat) := {q : Ask I B // Safe q}

variable {R : FilterWord} {D : Type}
    (u : Keeps R) (tag : History I B → Valid I B → Shared.Status D)

def restricted (u : Keeps R) (tag : History I B → Valid I B → Shared.Status D) : Contract I B (Ask I B) (Valid I B) D where
  passes a := answer R a.row
  respects a b eq := by
    funext q
    exact propext ((diagonal a.bound b.bound u a.diagonal b.diagonal).mp eq q)
  request q z := z=q.val
  status := tag

def Ready (t : Valid I B → Shared.Status D) :=
  ∃ T, ∀ q : Valid I B, Late T q.val.extension → t q=.ready

theorem restrictedLaw (a b : History I B) (d : Ready (tag a)) :
    code (restricted u tag) a = code (restricted u tag) b ↔
      tag a=tag b ∧ signature a=signature b := by
  constructor
  · intro e
    have same : tag a=tag b := congrArg Prod.fst e
    obtain ⟨T,t⟩ := d
    have o := (minimalCode _ a b).mpr e
    have lateAll : Eventual (fun q : Ask I B => Late T q.extension) :=
      ⟨T,fun _ f => f⟩
    refine ⟨same,(historyKey a b).mpr ((full a.bound b.bound a.diagonal b.diagonal).mpr
      ((pure a.bound b.bound u lateAll).mp ?_))⟩
    rintro q ⟨s,l⟩
    have f := t ⟨q,s⟩ l
    have g : tag b ⟨q,s⟩=.ready := by rw [←same];exact f
    have y := o ⟨q,s⟩
    simpa [observe,Shared.obs,state,restricted,Shared.Sub,f,g,Shared.emit] using y
  rintro ⟨same,p⟩
  exact factor _ a b p same

#print axioms restrictedLaw
end Routed
end Envelope
