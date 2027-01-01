import ObligationForget
namespace Envelope
namespace HistoryObligation
open HistoryFrontierTags Cache Cache.Residence Cache.Causal Cache.Preview Cache.Belief HistoryResidence HistoryPreview Cache.Obligation
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {I : Nat → Prop} {B : Nat} {Y Z : Type} (P : Panel I B X Y Z)
  {L : List (Joint.History I B)} {n j : Nat}
  {s : Cap (HistoryFrontierTags.Entry L)} {d : Cap (Joint.Code X Y Z)}

theorem law (b : 1≤n) (m : ∀ a∈L, Bad P a → Earlier P.base a) :
    ExistsRule n j E s d (encodeEntry P) ∧ Window P n E s d ↔
      Covers P L ∧ Obligation.Test (E:=E) (language s n)
        (Obligation.observe (encodeEntry P) j) (encodeEntry P) d := by
  rw [HistoryPreview.law P b m,Obligation.equivalent (src:=s) (fun _ h => h.2)]

#print axioms law
end HistoryObligation
end Envelope
