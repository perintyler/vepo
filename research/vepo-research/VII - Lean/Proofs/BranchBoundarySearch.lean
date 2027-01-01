import BranchBoundaryPath
namespace Envelope
namespace HistoryBranchBoundary
open HistoryBranchDiagnosis HistoryBranchCompact HistoryBranchSize HistoryBranchHierarchy HistoryBranchAugment HistoryBranchCorpus HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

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

variable {mode : Option Bool}

theorem completeLocal (p : ∀ t∈border ts, t∉needs mode ts) : needs mode ts=[] := by
  apply List.eq_nil_iff_forall_not_mem.mpr
  intro t r
  cases mode with
  | none =>
    obtain ⟨⟨s,m,i,_,rfl⟩,_⟩ := HistoryBranchHierarchy.member.mp r
    exact p _ (neighbor (Numbering.included m) i) r
  | some b =>
    obtain ⟨⟨s,m,z⟩,u⟩ := membership.mp r
    rcases z with ⟨⟨i,rfl⟩|q,_⟩|⟨i,rfl,_⟩
    · exact p _ (neighbor (Numbering.included m) i) r
    · exact u (allSwaps (rawOnly:=b) p m q)
    exact p _ (neighbor (Numbering.included m) i) r

def seek (mode : Option Bool) (ts : List (List (Event (Pattern n) E))) :=
  (border ts).find? (HistoryBranchDiagnosis.absent mode ts)

theorem pass : seek mode ts=none ↔ HistoryBranchDiagnosis.passes mode ts=true := by
  rw [← HistoryBranchDiagnosis.law,noneLaw,seek,List.find?_eq_none]
  constructor
  · exact fun h => completeLocal (fun _ p a => h _ p (absentLaw.mpr a))
  intro e x _ h
  have y := absentLaw.mp h
  rw [e] at y
  cases y

def diagnose (mode : Option Bool) (ts : List (List (Event (Pattern n) E))) :=
  if HistoryBranchDiagnosis.passes mode ts then none else seek mode ts

theorem same : diagnose mode ts=seek mode ts := by
  unfold diagnose
  split
  · exact (pass.mpr ‹_›).symm
  rfl

theorem fast (mode : Option Bool) (ts : List (List (Event (Pattern n) E))) :
    (if HistoryBranchDiagnosis.passes mode ts then none else HistoryBranchDiagnosis.find mode ts)
      =HistoryBranchDiagnosis.find mode ts := by
  split
  · exact ((HistoryBranchDiagnosis.law _ _).mpr ‹_›).symm
  rfl

#print axioms completeLocal
#print axioms pass
#print axioms same
#print axioms fast
end HistoryBranchBoundary
end Envelope
