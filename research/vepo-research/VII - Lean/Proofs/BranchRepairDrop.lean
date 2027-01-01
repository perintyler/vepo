import BranchBoundaryLaw
namespace Envelope
namespace HistoryBranchRepair
open HistoryBranchBoundary HistoryBranchDiagnosis HistoryBranchCompact HistoryBranchSize HistoryBranchHierarchy HistoryBranchAugment HistoryBranchCorpus HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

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

theorem nodup (mode : Option Bool) (ts : List (List (Event (Pattern n) E))) :
    (needs mode ts).Nodup := by
  cases mode with
  | none => exact HistoryBranchHierarchy.unique ts
  | some b => exact HistoryBranchAugment.unique b ts

theorem residual :
    t∈needs mode (HistoryBranchAugment.add ts xs) ↔ t∈needs mode ts ∧ t∉xs := by
  cases mode <;> simp only [needs,HistoryBranchHierarchy.member,membership,
    (stable ts xs).1,(stable ts xs).2,List.mem_append,not_or,and_assoc]

theorem smaller (h : HistoryBranchBoundary.diagnose mode ts=some t) :
    (needs mode ts).length=(needs mode (HistoryBranchAugment.add ts [t])).length+1 := by
  have z := (HistoryBranchBoundary.sound h).2
  have p : (t :: needs mode (HistoryBranchAugment.add ts [t])).Nodup :=
    List.nodup_cons.mpr ⟨by simp [residual],nodup _ _⟩
  apply sameSize (nodup mode ts) p
  intro x
  rw [List.mem_cons,residual,List.mem_singleton]
  grind

theorem join (ts : List (List (Event (Pattern n) E))) (t : Pattern n) (xs : List (Pattern n)) :
    HistoryBranchAugment.add ts (t::xs) =
    HistoryBranchAugment.add (HistoryBranchAugment.add ts [t]) xs := by
  simp [HistoryBranchAugment.add]

#print axioms nodup
#print axioms residual
#print axioms smaller
#print axioms join
end HistoryBranchRepair
end Envelope
