import ViewRepairJoint
namespace Envelope
namespace HistoryViewRepair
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

variable [DecidableEq K] [DecidableEq E]

def report (mode : Option Bool) (ts us : List (List (Event (Pattern n) E)))
    (key : Pattern n → K) (anchor : List (Event (Pattern n) E)) (cap : Cap K) (b : Nat) :=
  (solve mode (ts++us) b,ViewCore.diagnose ts us key anchor cap)

def wins (mode : Option Bool) (ts us : List (List (Event (Pattern n) E)))
    (key : Pattern n → K) (anchor : List (Event (Pattern n) E)) (cap : Cap K) (b : Nat) :=
  let ans := report mode ts us key anchor cap b
  ans.1.1 && ans.2.isNone

theorem law (a : anchor∈ts) :
    wins mode ts us key anchor cap b=true ↔ Goal mode ts us key anchor cap b := by
  simp only [wins,report,Bool.and_eq_true,Option.isNone_iff_eq_none,ViewCore.passed a,
    HistoryBranchRepair.law,factor a]

theorem success (a : anchor∈ts)
    (h : report mode ts us key anchor cap b=((true,xs),none)) :
    xs.length≤b ∧ HistoryBranchDiagnosis.passes mode (HistoryBranchAugment.add (ts++us) xs)=true ∧
    Follows (corpus (HistoryBranchAugment.add (ts++us) xs))
      (labelAt (corpus ts) key anchor (ViewFirst.chooseDepth ts key anchor cap)) key cap
      (ViewShared.joint ts us key anchor cap) ∧
    ∀ ys, HistoryBranchDiagnosis.passes mode (HistoryBranchAugment.add (ts++us) ys)=true →
      xs.length≤ys.length := by
  obtain ⟨t,v⟩ := Prod.mk.inj h
  have k : (solve mode (ts++us) b).1=true := congrArg Prod.fst t
  have z := HistoryBranchRepair.success k
  rw [t] at z
  exact ⟨z.1,z.2.1,(unchanged a).mpr (ViewCore.positive a v),z.2.2⟩

theorem robust (a : anchor∈ts) (v : Chosen ts us xs key anchor cap schedule)
    (r : Pace (corpus (HistoryBranchAugment.add (ts++us) xs)) schedule) :
    Follows (corpus (HistoryBranchAugment.add (ts++us) xs))
      (mixed (corpus ts) key anchor schedule) key cap (ViewShared.joint ts us key anchor cap) := by
  have e : corpus (HistoryBranchAugment.add (ts++us) xs) ([]++anchor) :=
    List.mem_append.mpr (.inl (List.mem_append.mpr (.inl a)))
  have t := (earliest a (v [] anchor e)).1
  exact mixedPolicy a (startPolicy a t) (fun _ h => (earliest a h).2) v r

theorem budgetFailure (h : (report mode ts us key anchor cap b).1=(false,xs)) :
    xs.Nodup ∧ xs.length=b+1 ∧
    ∀ ys, HistoryBranchDiagnosis.passes mode (HistoryBranchAugment.add (ts++us) ys)=true →
      xs⊆ys := by
  change solve mode (ts++us) b=(false,xs) at h
  have z := shortfall (show (solve mode (ts++us) b).1=false from congrArg Prod.fst h)
  rwa [h] at z

theorem policyFailure {vs : List (List (Event (Pattern n) E))} (a : anchor∈ts)
    (h : (report mode ts us key anchor cap b).2=some vs) :
    vs.Sublist us ∧ vs.Nodup ∧ vs.length≤cap.entries+1 ∧
      ∀ ws, vs⊆ws → ∀ m budget, ¬Goal m ts ws key anchor cap budget := by
  obtain ⟨r,u,z,k,_⟩ := ViewCore.negative a h
  exact ⟨r,u,z,fun _ j _ _ p => k (ViewFirst.restrict (fun _ v => j v) ((factor a).mp p).2)⟩

#print axioms law
#print axioms success
#print axioms robust
#print axioms budgetFailure
#print axioms policyFailure
end HistoryViewRepair
end Envelope
