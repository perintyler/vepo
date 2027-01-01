import ViewFaithNeed
namespace Envelope
namespace HistoryFaithRepair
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

open Cache.ViewLoop Cache.ViewShared Cache.ViewReset
variable {p : View K E → List K} {schedule : Label (Pattern n) E Nat}

open HistoryViewRepair Cache.Recode
variable {vs : List (List (Event (Pattern n) E))}

variable [DecidableEq K]

def pairs (ts : List (List (Event (Pattern n) E))) (xs : List (Pattern n)) :=
  (Numbering.hits ts).flatMap fun x => (entries ts ++ xs).map fun y => (x,y)

def clash (ts : List (List (Event (Pattern n) E))) (key : Pattern n → K) (xs : List (Pattern n)) :=
  (pairs ts xs).find? fun v => decide (key v.1=key v.2) &&
    !(HistoryGroupPanel.pack v.1 == HistoryGroupPanel.pack v.2)

omit [DecidableEq K] in
theorem pairsLaw : (s,t)∈pairs ts xs ↔ s∈Numbering.hits ts ∧ t∈entries ts++xs := by
  simp [pairs]
  grind

theorem clear : clash ts key xs=none ↔ SafeOn ts key xs := by
  rw [clash,List.find?_eq_none]
  simp only [Bool.and_eq_true,decide_eq_true_eq,Bool.not_eq_true',Bool.eq_false_iff,Ne,
    beq_iff_eq,HistoryGroupPanel.packed]
  constructor
  · intro h x m y r e
    exact Classical.byContradiction fun v => h (x,y) (pairsLaw.mpr ⟨m,r⟩) ⟨e,v⟩
  rintro h ⟨x,y⟩ m ⟨e,v⟩
  exact v (h x (pairsLaw.mp m).1 y (pairsLaw.mp m).2 e)

theorem conflict (h : clash ts key (solve mode ts b).2=some (s,t)) :
    s∈Numbering.hits ts ∧ key s=key t ∧ s≠t ∧
    ∀ ys, HistoryBranchDiagnosis.passes mode (HistoryBranchAugment.add ts ys)=true →
      t∈entries ts++ys ∧ ¬SafeOn ts key ys := by
  obtain ⟨a,r⟩ := pairsLaw.mp (List.mem_of_find?_eq_some h)
  have v := List.find?_some h
  simp only [Bool.and_eq_true,decide_eq_true_eq,Bool.not_eq_true',Bool.eq_false_iff,Ne,
    beq_iff_eq,HistoryGroupPanel.packed] at v
  refine ⟨a,v.1,v.2,?_⟩
  intro ys p
  have t' : t∈entries ts++ys :=
    List.mem_append.mpr ((List.mem_append.mp r).imp id
      (fun m => HistoryBranchRepair.forced mode ts (b+1) p m))
  exact ⟨t',fun u => v.2 (u _ a _ t' v.1)⟩

variable [DecidableEq E]

def verify (mode : Option Bool) (ts us : List (List (Event (Pattern n) E)))
    (key : Pattern n → K) (anchor : List (Event (Pattern n) E)) (cap : Cap K) (b : Nat) :=
  let z := HistoryViewRepair.report mode ts us key anchor cap b
  z.1.1 && z.2.isNone && (clash (ts++us) key z.1.2).isNone

theorem verifyLaw (a : anchor∈ts) :
    verify mode ts us key anchor cap b=true ↔ FaithGoal mode ts us key anchor cap b := by
  rw [minimum a,← HistoryViewRepair.law a,← clear]
  simp only [verify,wins,HistoryViewRepair.report,Bool.and_eq_true,Option.isNone_iff_eq_none]

#print axioms pairsLaw
#print axioms clear
#print axioms conflict
#print axioms verifyLaw
end HistoryFaithRepair
end Envelope
