import AttachFaults
import Joint
namespace Envelope
namespace Attached
open Prune Leaves
variable {I : Nat → Prop} {H G : Row} {B s a x y c n k m T : Nat} {w : Word} {E : Extension}

open Joint
variable {D Err : Type} {R : FilterWord}

def contract (R : FilterWord) (u : Keeps R) (tag : History I B → Ask I B → Shared.Status D) :
    Contract I B (Ask I B) (Ask I B) D where
  passes a := answer R a.row
  respects a b eq := by
    funext q
    exact propext ((diagonal a.bound b.bound u a.diagonal b.diagonal).mp eq q)
  request q z := z=q
  status := tag

variable (u : Keeps R) (tag : History I B → Ask I B → Shared.Status D)
  (a b : History I B)

theorem read :
    observe (contract R u tag) a =
      fun q => Shared.emit (tag a q) (answer R a.row q) := by
  funext q
  unfold observe Shared.obs state contract
  simp [Shared.Sub]

theorem complete :
    code (contract R u tag) a = code (contract R u tag) b ↔
      tag a=tag b ∧ TestsOn R (fun q => tag a q=.ready) a.row b.row := by
  constructor
  · intro e
    have t : tag a=tag b := congrArg Prod.fst e
    refine ⟨t,fun q r => ?_⟩
    have z := (minimalCode _ a b).mpr e
    unfold Vepo.Agree at z
    rw [read,read,← t] at z
    simpa [Shared.emit,r] using z q
  rintro ⟨t,p⟩
  apply (minimalCode _ a b).mp
  unfold Vepo.Agree
  rw [read,read,← t]
  intro q
  dsimp only
  cases r : tag a q with
  | failed _ => rfl
  | ready => exact congrArg Shared.Answer.verdict (propext (p q r))

theorem signatureLaw (l : Covers (fun q => tag a q=.ready) a.row)
    (r : Covers (fun q => tag b q=.ready) b.row) :
    code (contract R u tag) a = code (contract R u tag) b ↔
      tag a=tag b ∧ signature a=signature b := by
  rw [complete,historyKey,full a.bound b.bound a.diagonal b.diagonal]
  apply and_congr_right
  intro t
  rw [← t] at r
  exact partialLaw a.bound b.bound u l r

#print axioms complete
#print axioms signatureLaw
end Attached
end Envelope
