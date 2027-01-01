import CorpusPolicy
namespace Envelope
namespace HistoryCorpus
open Cache Cache.Support HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {I : Nat → Prop} {B : Nat} {Y Z : Type} (P : Panel I B X Y Z)
  {L : List (Joint.History I B)} {ts : List (List (Event (HistoryFrontierTags.Entry L) E))}
  {d : Cap (Joint.Code X Y Z)} {g : Label (HistoryFrontierTags.Entry L) E O}

theorem hidden : ¬Accurate P ts ↔ ∃ b∈seen ts, Bad P b ∧ Marks P b := by
  classical
  rw [accuracy]
  constructor
  · intro n
    apply Classical.byContradiction
    intro no
    apply n
    intro a z
    rw [keyLaw]
    constructor
    · rintro ⟨t,u⟩
      refine ⟨t,?_⟩
      apply Classical.byContradiction
      exact fun e => no ⟨a,z,(badLaw P).mpr ⟨t,e⟩,u⟩
    rintro ⟨t,s⟩
    refine ⟨t,?_⟩
    intro x _
    rw [← honors P s]
    exact allPass P x
  rintro ⟨b,z,bad,l⟩ r
  have t := (badLaw P).mp bad
  exact t.2 ((r b z).mp ((keyLaw P).mpr ⟨t.1,l⟩)).2

theorem exactCoverage (m : ∀ a∈L, Bad P a → Earlier P.base a) :
    (Accurate P ts ↔ Recognizes P L) ↔
    (∀ a, Minimal Earlier L (Bad P) a → Marks P a →
      ∃ b∈seen ts, Bad P b ∧ Marks P b) := by
  constructor
  · intro r a v t
    exact (hidden P).mp (fun h => (HistoryFrontierTags.law P m).mp (r.mp h) a v t)
  exact represented P m

#print axioms hidden
#print axioms exactCoverage
end HistoryCorpus
end Envelope
