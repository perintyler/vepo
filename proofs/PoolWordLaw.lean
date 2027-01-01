import PoolRead
namespace Envelope
namespace HistoryBranchWord
open HistoryBranches HistoryBranchPool HistoryBranchPair HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat} {s t g : Pattern n} {groups : List (Pattern n)} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat}

def observed (groups : List (Pattern n)) (s : Pattern n) :=
  fun g => g∈groups ∧ accepted s g

theorem same (groups : List (Pattern n)) (s t : Pattern n) :
    observed groups s=observed groups t ↔ profile groups s=profile groups t := by
  rw [profile,profile,List.map_inj_left]
  constructor
  · intro h g p
    apply Bool.eq_iff_iff.mpr
    have v := congrFun h g
    simpa [observed,p,wordTest] using v
  intro h
  funext g
  apply propext
  by_cases b : g∈groups
  · simp [observed,b,wordTest,h g b]
  simp [observed,b]

variable {ts : List (List (Event (Pattern n) E))}

theorem faithful (ts : List (List (Event (Pattern n) E))) (groups : List (Pattern n)) :
    Recode.Faithful (corpus ts) id (observed groups) ↔
    Recode.Faithful (corpus ts) id (profile groups) := by
  constructor
  · intro h
    exact ⟨fun _ a _ b e => (same _ _ _).mp (h.1 _ a _ b e),
      fun _ a _ b e => h.2 _ a _ b ((same _ _ _).mpr e)⟩
  intro h
  exact ⟨fun _ a _ b e => (same _ _ _).mpr (h.1 _ a _ b e),
    fun _ a _ b e => h.2 _ a _ b ((same _ _ _).mp e)⟩

theorem support (ts : List (List (Event (Pattern n) E))) :
    (∀ groups, Recode.Faithful (corpus ts) id (observed groups) ↔ EnoughFor ts groups) ↔
    HistoryBranchSupport.Peak ts := by
  simp only [faithful,HistoryBranchSupport.exact]

variable {U : Type} {p : Label (Pattern n) E O} {q : Label (Pattern n) E U}
  [DecidableEq O] [DecidableEq U]

theorem checked (h : HistoryBranchSupport.Peak ts) :
    (Recode.Faithful (corpus ts) id (observed groups) ∧ Preserves (corpus ts) id p q) ↔
    EnoughFor ts groups ∧
    compareLabels ts (profile groups) p q 1 (fun _ => 0) (fun _ => 1)=true := by
  rw [faithful]
  exact HistoryBranchSupport.checked h

#print axioms same
#print axioms faithful
#print axioms support
#print axioms checked
end HistoryBranchWord
end Envelope
