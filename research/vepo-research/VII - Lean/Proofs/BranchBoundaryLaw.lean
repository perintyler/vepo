import BranchBoundarySearch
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

theorem sound (h : diagnose mode ts=some t) : t∈border ts ∧ t∈needs mode ts := by
  rw [same,seek] at h
  exact ⟨List.mem_of_find?_eq_some h,absentLaw.mp (List.find?_some h)⟩

theorem law : diagnose mode ts=none ↔ needs mode ts=[] := by
  rw [same,pass,← HistoryBranchDiagnosis.law,noneLaw]

theorem necessary (h : diagnose mode ts=some t) {xs : List (Pattern n)}
    (p : HistoryBranchDiagnosis.passes mode (HistoryBranchAugment.add ts xs)=true) : t∈xs :=
  (addition _ _ _).mp p (sound h).2

theorem new (h : diagnose mode ts=some t) : t∉entries ts := by
  have u := (Bool.and_eq_true_iff.mp (absentLaw.mpr (sound h).2)).1
  intro m
  simp [presentLaw.mpr m] at u

def reports (ts : List (List (Event (Pattern n) E))) :=
  [none,some false,some true].map fun b => (diagnose b ts).map HistoryGroupPanel.pack

def simple := seed (fun i : Fin 3 => decide (i.val=0))

theorem beyond : reports simple=[none,some 2,some 2] ∧
    ((Numbering.hits simple).flatMap around).map HistoryGroupPanel.pack=[0,3,5] := by
  decide +kernel

#print axioms sound
#print axioms law
#print axioms necessary
#print axioms new
#print axioms beyond
end HistoryBranchBoundary
end Envelope
