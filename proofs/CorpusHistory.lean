import CorpusMissing
namespace Envelope
namespace HistoryCorpus
open Cache Cache.Support HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {I : Nat → Prop} {B : Nat} {Y Z : Type} (P : Panel I B X Y Z)
  {L : List (Joint.History I B)} {ts : List (List (Event (HistoryFrontierTags.Entry L) E))}
  {d : Cap (Joint.Code X Y Z)} {g : Label (HistoryFrontierTags.Entry L) E O}

def seen (ts : List (List (Event (HistoryFrontierTags.Entry L) E))) :=
  (entries ts).map Subtype.val

def Accurate (ts : List (List (Event (HistoryFrontierTags.Entry L) E))) :=
  Answers ts (encodeEntry P) (askEntry P) (answerCode P)

theorem accuracy :
    Accurate P ts ↔ Recognizes P (seen ts) := by
  rw [Accurate,Support.law]
  constructor
  · intro h a v
    obtain ⟨x,p,rfl⟩ := List.mem_map.mp v
    exact Iff.of_eq (Sum.inl.inj (h x p none))
  rintro h x p (_|y)
  · exact congrArg Sum.inl (propext (h x.val (List.mem_map_of_mem p)))
  exact congrArg Sum.inr (Joint.correct (contract P) x.val y)

theorem localLaw (m : ∀ a∈seen ts, Bad P a → Earlier P.base a) :
    Accurate P ts ↔ Covers P (seen ts) :=
  (accuracy P).trans (HistoryFrontierTags.law P m)

theorem global (m : ∀ a∈L, Bad P a → Earlier P.base a)
    (p : ∀ a, Minimal Earlier L (Bad P) a → a∈seen ts) :
    Accurate P ts ↔ Recognizes P L := by
  rw [accuracy]
  constructor
  · intro h
    apply (HistoryFrontierTags.law P m).mpr
    intro a v r
    have z := (badLaw P).mp v.2.1
    exact z.2 (((h a (p a v)).mp ((keyLaw P).mpr ⟨z.1,r⟩)).2)
  intro h a z
  obtain ⟨x,_,rfl⟩ := List.mem_map.mp z
  exact h _ x.property

#print axioms accuracy
#print axioms localLaw
#print axioms global
end HistoryCorpus
end Envelope
