import GroupMinimum
namespace Envelope
namespace GroupCache
open HistoryGroupPanel HistoryStarPanel Cache.Numbering Cache.Recode Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n m : Nat} {ts : List (List (Event X E))} {v : X → Nat} {eq : X → X → Bool}
  {x y : X} {g : Menu n m}

variable {U : Type} {p : Label X E O} {q : Label X E U} [DecidableEq O] [DecidableEq U]

theorem transfer (a : Faithful (corpus ts) f (key v g)) :
    Preserves (corpus ts) f p q ↔
    compareLabels ts (key v g) p q 1 (fun _ => 0) (fun _ => 1)=true :=
  Recode.finite a

theorem checked (a : Numbering.Exact ts f eq) (n m : Nat) (v : X → Nat) :
    ((∃ g : Menu n m, Faithful (corpus ts) f (key v g)) ∧
      Preserves (corpus ts) f p q) ↔
    Compatible ts f n v ∧ diversity ts f ≤ 2^m ∧
      compareLabels ts (key v (build ts eq n m v)) p q 1 (fun _ => 0) (fun _ => 1)=true := by
  rw [law]
  exact ⟨fun ⟨⟨c,b⟩,h⟩ => ⟨c,b,(transfer (achieves a c b)).mp h⟩,
    fun ⟨c,b,h⟩ => ⟨⟨c,b⟩,(transfer (achieves a c b)).mpr h⟩⟩

#print axioms transfer
#print axioms checked
end GroupCache
end Envelope
