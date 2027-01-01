import BranchDiagnosisFind
namespace Envelope
namespace HistoryBranchDiagnosis
open HistoryBranchCompact HistoryBranchSize HistoryBranchHierarchy HistoryBranchAugment HistoryBranchCorpus HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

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

def passes (mode : Option Bool) (ts : List (List (Event (Pattern n) E))) :=
  match mode with
  | none => maximal ts
  | some b => HistoryBranchCompact.check b ts

theorem addition (mode : Option Bool) (ts : List (List (Event (Pattern n) E)))
    (xs : List (Pattern n)) :
    passes mode (HistoryBranchAugment.add ts xs)=true ↔ needs mode ts ⊆ xs := by
  have h := HistoryBranchHierarchy.law ts xs
  match mode with
  | none => exact (reducedTest _).trans h.1
  | some false => exact (jointTest _).trans h.2.1
  | some true => exact (rawTest _).trans h.2.2

theorem law (mode : Option Bool) (ts : List (List (Event (Pattern n) E))) :
    find mode ts=none ↔ passes mode ts=true := by
  have p := addition mode ts []
  simp [HistoryBranchAugment.add] at p
  rw [noneLaw,p]

theorem necessary (h : find mode ts=some t) {xs : List (Pattern n)}
    (p : passes mode (HistoryBranchAugment.add ts xs)=true) : t∈xs :=
  (addition _ _ _).mp p (someLaw h)

theorem newEntry (h : find mode ts=some t) : t∉entries ts := by
  have p := absentLaw.mpr (someLaw h)
  have u := (Bool.and_eq_true_iff.mp p).1
  intro m
  simp [presentLaw.mpr m] at u

def report (ts : List (List (Event (Pattern n) E))) :=
  [none,some false,some true].map fun b => (find b ts).map HistoryGroupPanel.pack

theorem mixed : report (seed (fun i : Fin 3 => decide (i.val=0))) =
    [none,some 6,some 6] := by decide +kernel

#print axioms addition
#print axioms law
#print axioms necessary
#print axioms newEntry
#print axioms mixed
end HistoryBranchDiagnosis
end Envelope
