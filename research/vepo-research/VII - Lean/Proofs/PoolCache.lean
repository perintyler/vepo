import PoolCount
namespace Envelope
namespace HistoryBranchPool
open HistoryBranchPair HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat} {s t g : Pattern n} {groups : List (Pattern n)} {i : Fin n}

variable {ts : List (List (Event (Pattern n) E))}

def Neighbors (ts : List (List (Event (Pattern n) E))) :=
  ∀ s∈Numbering.hits ts, ∀ i, toggled s i∈entries ts

def EnoughFor (ts : List (List (Event (Pattern n) E))) (groups : List (Pattern n)) :=
  ∀ s∈Numbering.hits ts, Covers groups s

theorem recode (a : EnoughFor ts groups) :
    Recode.Faithful (corpus ts) id (profile groups) := by
  refine ⟨fun _ _ _ _ e => congrArg (profile groups) e,?_⟩
  intro x p y _ h
  exact sufficient (a x (Numbering.hit.mpr p)) y h

theorem iffExact (h : Neighbors ts) :
    Recode.Faithful (corpus ts) id (profile groups) ↔ EnoughFor ts groups := by
  refine ⟨fun r x p => need (fun i e => ?_),recode⟩
  have b : toggled x i=x := r.2 x (Numbering.hit.mp p) _
    (Numbering.got.mp (h x p i)) e
  have v := congrFun b i
  simp [toggled] at v

variable {U : Type} {p : Label (Pattern n) E O} {q : Label (Pattern n) E U}
  [DecidableEq O] [DecidableEq U]

theorem checked (h : Neighbors ts) :
    (Recode.Faithful (corpus ts) id (profile groups) ∧ Preserves (corpus ts) id p q) ↔
    EnoughFor ts groups ∧
    compareLabels ts (profile groups) p q 1 (fun _ => 0) (fun _ => 1)=true := by
  rw [iffExact h]
  exact ⟨fun ⟨a,b⟩ => ⟨a,(Recode.finite (recode a)).mp b⟩,
    fun ⟨a,b⟩ => ⟨a,(Recode.finite (recode a)).mpr b⟩⟩

#print axioms recode
#print axioms iffExact
#print axioms checked
end HistoryBranchPool
end Envelope
