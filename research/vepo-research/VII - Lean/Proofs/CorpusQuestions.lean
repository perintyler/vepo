import QuerySelect
namespace Envelope
namespace HistoryCorpus
open Cache Cache.Support HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {I : Nat → Prop} {B : Nat} {Y Z : Type} (P : Panel I B X Y Z)
  {L : List (Joint.History I B)} {ts : List (List (Event (HistoryFrontierTags.Entry L) E))}
  {d : Cap (Joint.Code X Y Z)} {g : Label (HistoryFrontierTags.Entry L) E O}
open Cache.QueryBasis Cache.Numbering
variable {U : Type} {h : Label (HistoryFrontierTags.Entry L) E U}
  {qs : List Y} {bit : HistoryFrontierTags.Entry L → HistoryFrontierTags.Entry L → Y → Bool}

def ordinary (x : HistoryFrontierTags.Entry L) := Joint.observe (contract P) x.val

theorem represents : Represents (entries ts) (encodeEntry P) (ordinary P) :=
  fun x _ y _ => (Joint.minimalCode (contract P) x.val y.val).symm

theorem existsList (ts : List (List (Event (HistoryFrontierTags.Entry L) E))) :
    ∃ qs : List Y, qs.length≤QueryBasis.width (entries ts) (encodeEntry P)-1 ∧
      Enough ts (encodeEntry P) (ordinary P) qs :=
  QueryBasis.basis (represents P)

theorem checked [DecidableEq O] [DecidableEq U]
    (m : ∀ x∈seen ts, Bad P x → Earlier P.base x)
    (v : Honest ts (ordinary P) qs bit)
    (z : Enough ts (encodeEntry P) (ordinary P) qs) :
    Accurate P ts ∧ (∀ d, Works P ts g d → Works P ts h d) ↔
      Covers P (seen ts) ∧ compareLabels ts (number ts (reads (ordinary P) qs bit))
        g h 1 (fun _ => 0) (fun _ => 1)=true :=
  certified P ((QueryBasis.criterion (represents P) v).mpr z) m

#print axioms represents
#print axioms existsList
#print axioms checked
end HistoryCorpus
end Envelope
