import AttachKey
namespace Envelope
namespace Attached
open Prune Leaves
variable {I : Nat → Prop} {H G : Row} {B s a x y c n k m T : Nat} {w : Word} {E : Extension}

open Joint Cache
variable {D Err : Type} {R : FilterWord}
  (u : Keeps R) (tag : History I B → Ask I B → Shared.Status D)

abbrev Packed (I : Nat → Prop) (B : Nat) (D : Type) := Code (Ask I B) (Ask I B) D

theorem decode (z : History I B) (q : Ask I B) :
    unpack (contract R u tag) (code (contract R u tag) z) q =
      Shared.emit (tag z q) (answer R z.row q) := by
  rw [correct,read]

theorem replay {src : Cap (History I B)} {dst : Cap (Packed I B D)}
    (slots : src.entries ≤ dst.entries) (bytes : src.bytes ≤ dst.bytes)
    (size : ∀ a, dst.weight (code (contract R u tag) a) ≤ src.weight a)
    (trace : List (Event (History I B) Err)) (ok : Plan src [] trace) :
    Plan dst [] (trace.map (encode (code (contract R u tag)))) ∧
    ∀ q, (trace.map (encode (code (contract R u tag)))).map
      (value (unpack (contract R u tag)) q) =
        trace.map (value (fun z p => Shared.emit (tag z p) (answer R z.row p)) q) :=
  ⟨simulate slots bytes size ok,
    fun q => Cache.replay _ _ (decode u tag) q trace⟩

theorem silence (d : D) :
    ∃ a b : History Fork.V 3, signature a≠signature b ∧
      code (contract R u (fun _ _ => .failed d)) a =
      code (contract R u (fun _ _ => .failed d)) b := by
  let a : History Fork.V 3 := ⟨_,Fork.hb,Fork.hu⟩
  let b : History Fork.V 3 := ⟨_,Fork.gb,Fork.gu⟩
  refine ⟨a,b,fun e => Fork.gap ?_,(complete _ _ _ _).mpr ⟨rfl,?_⟩⟩
  · exact (full a.bound b.bound a.diagonal b.diagonal).mp ((historyKey a b).mp e)
  intro q e
  contradiction

#print axioms replay
#print axioms silence
end Attached
end Envelope
