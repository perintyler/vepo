import CorpusHistory
namespace Envelope
namespace HistoryCorpus
open Cache Cache.Support HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {I : Nat → Prop} {B : Nat} {Y Z : Type} (P : Panel I B X Y Z)
  {L : List (Joint.History I B)} {ts : List (List (Event (HistoryFrontierTags.Entry L) E))}
  {d : Cap (Joint.Code X Y Z)} {g : Label (HistoryFrontierTags.Entry L) E O}
variable {U : Type} {h : Label (HistoryFrontierTags.Entry L) E U}

theorem represented (m : ∀ a∈L, Bad P a → Earlier P.base a)
    (p : ∀ a, Minimal Earlier L (Bad P) a → Marks P a →
      ∃ b∈seen ts, Bad P b ∧ Marks P b) :
    Accurate P ts ↔ Recognizes P L := by
  rw [accuracy]
  constructor
  · intro r
    apply (HistoryFrontierTags.law P m).mpr
    intro a v t
    obtain ⟨b,w,bad,l⟩ := p a v t
    have z := (badLaw P).mp bad
    exact z.2 (((r b w).mp ((keyLaw P).mpr ⟨z.1,l⟩)).2)
  intro r a z
  obtain ⟨x,_,rfl⟩ := List.mem_map.mp z
  exact r _ x.property

def Works (ts : List (List (Event (HistoryFrontierTags.Entry L) E)))
    (g : Label (HistoryFrontierTags.Entry L) E O) (d : Cap (Joint.Code X Y Z)) :=
  Accurate P ts ∧ ∃ u, Follows (corpus ts) g (encodeEntry P) d u

theorem policy (m : ∀ a∈seen ts, Bad P a → Earlier P.base a) :
    Works P ts g d ↔ Covers P (seen ts) ∧ Test (corpus ts) g (encodeEntry P) d := by
  rw [Works,localLaw P m,Obligation.criterion]

theorem transfer :
    (∀ d, Works P ts g d → Works P ts h d) ↔
      (Accurate P ts → Preserves (corpus ts) (encodeEntry P) g h) := by
  exact ⟨fun r a c u => (r c ⟨a,u⟩).2,fun r c u => ⟨u.1,r u.1 c u.2⟩⟩

theorem law [DecidableEq O] [DecidableEq U] [DecidableEq (Joint.Code X Y Z)]
    (m : ∀ a∈seen ts, Bad P a → Earlier P.base a) :
    (∀ d, Works P ts g d → Works P ts h d) ↔
      (Covers P (seen ts) →
        compareLabels ts (encodeEntry P) g h 1 (fun _ => 0) (fun _ => 1)=true) := by
  rw [transfer,localLaw P m,BudgetCompare.binary]

#print axioms represented
#print axioms policy
#print axioms transfer
#print axioms law
end HistoryCorpus
end Envelope
