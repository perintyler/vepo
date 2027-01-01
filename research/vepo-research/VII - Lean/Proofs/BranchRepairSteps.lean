import BranchRepairDrop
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

def plan (mode : Option Bool) (ts : List (List (Event (Pattern n) E))) :
    Nat → List (Pattern n)
  | 0 => []
  | b+1 =>
    match HistoryBranchBoundary.diagnose mode ts with
    | none => []
    | some t => t :: plan mode (HistoryBranchAugment.add ts [t]) b

theorem quality (mode : Option Bool) (ts : List (List (Event (Pattern n) E))) (b : Nat) :
    (plan mode ts b).Nodup ∧ plan mode ts b ⊆ needs mode ts := by
  induction b generalizing ts with
  | zero => simp [plan]
  | succ b ih =>
    rw [plan]
    cases h : HistoryBranchBoundary.diagnose mode ts with
    | none => simp
    | some t =>
      obtain ⟨d,r⟩ := ih (HistoryBranchAugment.add ts [t])
      refine ⟨List.nodup_cons.mpr ⟨fun m => (residual.mp (r m)).2 (by simp),d⟩,?_⟩
      intro x p
      rcases List.mem_cons.mp p with rfl|u
      · exact (HistoryBranchBoundary.sound h).2
      exact (residual.mp (r u)).1

theorem extendsPlan (mode : Option Bool) (ts : List (List (Event (Pattern n) E)))
    {a b : Nat} (h : a≤b) : (plan mode ts a).IsPrefix (plan mode ts b) := by
  induction a generalizing ts b with
  | zero => exact ⟨_,rfl⟩
  | succ a ih =>
    cases b with
    | zero => omega
    | succ b =>
      rw [plan,plan]
      cases HistoryBranchBoundary.diagnose mode ts with
      | none => exact ⟨[],rfl⟩
      | some t =>
        obtain ⟨l,r⟩ := ih (HistoryBranchAugment.add ts [t]) (b:=b) (by omega)
        exact ⟨l,congrArg (List.cons t) r⟩

theorem size (mode : Option Bool) (ts : List (List (Event (Pattern n) E))) (b : Nat) :
    (plan mode ts b).length=min b (needs mode ts).length := by
  induction b generalizing ts with
  | zero => simp [plan]
  | succ b ih =>
    rw [plan]
    cases h : HistoryBranchBoundary.diagnose mode ts with
    | none => simp [HistoryBranchBoundary.law.mp h]
    | some t =>
      simp only [List.length_cons,ih]
      have p := smaller h
      omega

#print axioms quality
#print axioms extendsPlan
#print axioms size
end HistoryBranchRepair
end Envelope
