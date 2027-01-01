import RecodeAll
namespace Envelope
namespace HistoryCorpus
open Cache Cache.Support HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {I : Nat → Prop} {B : Nat} {Y Z : Type} (P : Panel I B X Y Z)
  {L : List (Joint.History I B)} {ts : List (List (Event (HistoryFrontierTags.Entry L) E))}
  {d : Cap (Joint.Code X Y Z)} {g : Label (HistoryFrontierTags.Entry L) E O}
variable {U J : Type} {h : Label (HistoryFrontierTags.Entry L) E U}
  {r : HistoryFrontierTags.Entry L → J} [DecidableEq O] [DecidableEq J]

theorem surrogate (a : Recode.Faithful (corpus ts) (encodeEntry P) r)
    (m : ∀ x∈seen ts, Bad P x → Earlier P.base x)
    {c : Cap J} (n : d.entries=c.entries) (b : d.bytes=c.bytes)
    (z : ∀ x, Recode.Demand (corpus ts) x → c.weight (r x)=d.weight (encodeEntry P x)) :
    Works P ts g d ↔ Covers P (seen ts) ∧ Compile.test ts g r c=true := by
  rw [Works,localLaw P m,Compile.law,Recode.law a n b z]

theorem compare [DecidableEq U] (a : Recode.Faithful (corpus ts) (encodeEntry P) r)
    (m : ∀ x∈seen ts, Bad P x → Earlier P.base x) :
    (∀ d, Works P ts g d → Works P ts h d) ↔
      (Covers P (seen ts) → compareLabels ts r g h 1 (fun _ => 0) (fun _ => 1)=true) := by
  rw [HistoryCorpus.transfer,localLaw P m,Recode.finite a]

theorem certified [DecidableEq U] (a : Recode.Faithful (corpus ts) (encodeEntry P) r)
    (m : ∀ x∈seen ts, Bad P x → Earlier P.base x) :
    Accurate P ts ∧ (∀ d, Works P ts g d → Works P ts h d) ↔
      Covers P (seen ts) ∧ compareLabels ts r g h 1 (fun _ => 0) (fun _ => 1)=true := by
  rw [HistoryCorpus.compare P a m,localLaw P m]
  exact ⟨fun b => ⟨b.1,b.2 b.1⟩,fun b => ⟨b.1,fun _ => b.2⟩⟩

#print axioms surrogate
#print axioms compare
#print axioms certified
end HistoryCorpus
end Envelope
