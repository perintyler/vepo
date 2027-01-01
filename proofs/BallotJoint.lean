import BallotStable
namespace Envelope
namespace Ballot
open Prune Leaves Attached Routed
variable {I : Nat → Prop} {H G : Row} {B K s a x y z c n k m T : Nat} {w : Word} {E : Extension}

open Joint
variable {D Err : Type}
    (p : History I B → Policy I B) (tag : History I B → Stable I B → Shared.Status D)

def contract : Contract I B (Stable I B) (Stable I B) D where
  passes a q := sees (p a) a.row q.val
  respects a b e := by
    funext q
    exact propext ((stableLaw a.bound b.bound (p a) (p b) 0).mpr
      ((full a.bound b.bound a.diagonal b.diagonal).mp e) q (fun _ _ => Nat.zero_le _))
  request q z := z=q
  status := tag

theorem read (a : History I B) (q : Stable I B) :
    observe (contract p tag) a q = Shared.emit (tag a q) (sees (p a) a.row q.val) := by
  simp [observe,Shared.obs,state,contract,Shared.Sub]

theorem codeLaw (a b : History I B)
    (d : ∃ T, ∀ q, Later T q → tag a q=.ready) :
    code (contract p tag) a = code (contract p tag) b ↔
      tag a=tag b ∧ signature a=signature b := by
  constructor
  · intro e
    have st : tag a=tag b := congrArg Prod.fst e
    obtain ⟨T,t⟩ := d
    refine ⟨st,(historyKey a b).mpr ((full a.bound b.bound a.diagonal b.diagonal).mpr
      ((stableLaw a.bound b.bound (p a) (p b) T).mp ?_))⟩
    intro q l
    have z := (minimalCode _ a b).mpr e q
    rw [read,read,←st,t q l] at z
    simpa [Shared.emit] using z
  rintro ⟨st,h⟩
  exact Joint.factor _ a b h st

theorem reuse {src : Cache.Cap (History I B)} {dst : Cache.Cap (Code (Stable I B) (Stable I B) D)}
    (slots : src.entries ≤ dst.entries) (bytes : src.bytes ≤ dst.bytes)
    (size : ∀ a, dst.weight (code (contract p tag) a) ≤ src.weight a)
    (trace : List (Cache.Event (History I B) Err)) (ok : Cache.Plan src [] trace) :
    Cache.Plan dst [] (trace.map (Cache.encode (code (contract p tag)))) ∧
    ∀ q, (trace.map (Cache.encode (code (contract p tag)))).map
      (Cache.value (unpack (contract p tag)) q) =
        trace.map (Cache.value (fun a q => Shared.emit (tag a q) (sees (p a) a.row q.val)) q) := by
  have r := Joint.reuse (contract p tag) slots bytes size trace ok
  have e : observe (contract p tag) =
      fun a q => Shared.emit (tag a q) (sees (p a) a.row q.val) :=
    funext fun a => funext (read p tag a)
  rwa [e] at r

#print axioms codeLaw
#print axioms reuse
end Ballot
end Envelope
