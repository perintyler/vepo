import PoolPeak
namespace Envelope
namespace HistoryBranchSupport
open HistoryBranchPool HistoryBranchPair HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat} {s t g : Pattern n} {groups : List (Pattern n)} {i : Fin n}
variable {ts : List (List (Event (Pattern n) E))} {x y : Pattern n}

variable {U : Type} {p : Label (Pattern n) E O} {q : Label (Pattern n) E U}
  [DecidableEq O] [DecidableEq U]

theorem checked (h : Peak ts) :
    (Recode.Faithful (corpus ts) id (profile groups) ∧ Preserves (corpus ts) id p q) ↔
    EnoughFor ts groups ∧
    compareLabels ts (profile groups) p q 1 (fun _ => 0) (fun _ => 1)=true := by
  exact ⟨fun ⟨a,b⟩ => ⟨sufficient ((tops ts).mpr h) groups a,(Recode.finite a).mp b⟩,
    fun ⟨a,b⟩ => ⟨recode a,(Recode.finite (recode a)).mpr b⟩⟩

theorem exact (ts : List (List (Event (Pattern n) E))) :
    (∀ groups, Recode.Faithful (corpus ts) id (profile groups) ↔ EnoughFor ts groups) ↔
    Peak ts :=
  ⟨fun h => (tops ts).mp ((law ts).mp fun g => (h g).mp),
   fun h g => ⟨sufficient ((tops ts).mpr h) g,recode⟩⟩

#print axioms checked
#print axioms exact
end HistoryBranchSupport
end Envelope
