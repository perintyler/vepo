import BeliefContrast
namespace Envelope
namespace HistoryPreview
open HistoryFrontierTags Cache Cache.Residence Cache.Causal Cache.Preview Cache.Belief HistoryResidence
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {I : Nat → Prop} {B : Nat} {Y Z : Type} (P : Panel I B X Y Z)
  {L : List (Joint.History I B)} {n j : Nat}
  {s : Cap (HistoryFrontierTags.Entry L)} {d : Cap (Joint.Code X Y Z)}

theorem plan (r : ExistsRule n j E s d (encodeEntry P)) : Short n s d (encodeEntry P) := by
  obtain ⟨_,h⟩ := r
  exact Preview.short h

theorem law (b : 1≤n) (m : ∀ a∈L, Bad P a → Earlier P.base a) :
    ExistsRule n j E s d (encodeEntry P) ∧ Window P n E s d ↔
      Covers P L ∧ Belief.Capacity (E:=E) (language s n) (encodeEntry P) j d := by
  rw [HistoryResidence.bounded P b m,← Belief.window]
  exact ⟨fun h => ⟨h.2.1,h.1⟩,fun h => ⟨h.2,h.1,HistoryPreview.plan P h.2⟩⟩

theorem errors [Nonempty E] (b : 1≤n) (m : ∀ a∈L, Bad P a → Earlier P.base a) :
    ExistsRule n j E s d (encodeEntry P) ∧ Window P n E s d ↔
      Covers P L ∧ Short n s d (encodeEntry P) ∧ Room (n-j) s d (encodeEntry P) := by
  rw [HistoryPreview.law P b m,← Belief.window,Preview.law]

#print axioms plan
#print axioms law
#print axioms errors
end HistoryPreview
end Envelope
