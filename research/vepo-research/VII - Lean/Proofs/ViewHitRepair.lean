import ViewHitIdentity
import PastViewRepair
namespace Envelope
namespace HistoryHitRepair
open HistoryColdRepair Cache.PastView HistoryBranchRepair HistoryBranchBoundary HistoryBranchDiagnosis HistoryBranchCompact HistoryBranchSize HistoryBranchHierarchy HistoryBranchAugment HistoryBranchCorpus HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {ws : List Word} {u v : Pattern n}
variable {A : Pattern n → Prop} {j : Fin n}

variable {k : Fin n} {l : List (Fin n)} {d : Nat}

open Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence
  Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder
  Cache.Compile Cache.BudgetCompare
variable {E O U : Type} {ts : List (List (Event (Pattern n) E))}

variable {D : List (Pattern n)} {rawOnly : Bool}

variable {mode : Option Bool} {xs : List (Pattern n)}

open Cache.SingletonTrace
variable {K : Type} {label : Label (Pattern n) E O} {key : Pattern n → K}
  {cap : Cap K} {b : Nat} {ys : List (Pattern n)}

variable {us : List (List (Event (Pattern n) E))} {anchor : List (Event (Pattern n) E)}
  {G : Nat → View K E → O}

theorem residual (h : ∀ x, x∈Numbering.hits (ts++us) ↔ x∈Numbering.hits ts) :
    t∈needs mode (ts++us) ↔ t∈needs mode ts ∧ t∉entries us := by
  have j : entries (ts++us)=entries ts ++ entries us := by simp [entries]
  cases mode <;> simp only [needs,HistoryBranchHierarchy.member,HistoryBranchAugment.membership,
    HistoryBranchHierarchy.demand,topAt,Must,Other,h,j,List.mem_append,not_or,and_assoc]

theorem positive (a : anchor∈ts)
    (p : ViewInterval.Can (corpus ts) (corpus us) key G anchor cap (d+1))
    (h : ViewHit.Closed (Recode.Demand (corpus ts)) (Recode.Demand (corpus us)) key) :
    t∈needs mode (ts++us) ↔ t∈needs mode ts ∧ t∉entries us :=
  residual (ViewHit.anchors a p h)

theorem fewer (a : anchor∈ts)
    (p : ViewInterval.Can (corpus ts) (corpus us) key G anchor cap (d+1))
    (h : ViewHit.Closed (Recode.Demand (corpus ts)) (Recode.Demand (corpus us)) key)
    (z : (solve mode ts b).1=true) : (solve mode (ts++us) b).1=true := by
  rw [HistoryBranchRepair.law,HistoryBranchRepair.budget] at z ⊢
  apply Nat.le_trans _ z
  apply (HistoryBranchRepair.nodup _ _).length_le_of_subset
  exact fun _ m => ((positive a p h).mp m).1

#print axioms residual
#print axioms positive
#print axioms fewer
end HistoryHitRepair
end Envelope
