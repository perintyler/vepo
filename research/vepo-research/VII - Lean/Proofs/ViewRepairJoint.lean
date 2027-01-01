import ViewRepairKeep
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

def Goal (mode : Option Bool) (ts us : List (List (Event (Pattern n) E)))
    (key : Pattern n → K) (anchor : List (Event (Pattern n) E)) (cap : Cap K) (b : Nat) :=
  ∃ xs : List (Pattern n), xs.length≤b ∧
    HistoryBranchDiagnosis.passes mode (HistoryBranchAugment.add (ts++us) xs)=true ∧
    ∃ d p, Follows (corpus (HistoryBranchAugment.add (ts++us) xs))
      (labelAt (corpus ts) key anchor d) key cap p

theorem factor (a : anchor∈ts) :
    Goal mode ts us key anchor cap b ↔
    HistoryBranchRepair.Feasible mode (ts++us) b ∧
    ViewFirst.Possible (corpus ts) (corpus us) key anchor cap := by
  constructor
  · rintro ⟨xs,l,r,d,p,h⟩
    exact ⟨⟨xs,l,r⟩,d,p,(unchanged a).mp h⟩
  rintro ⟨⟨xs,l,r⟩,d,p,h⟩
  exact ⟨xs,l,r,d,p,(unchanged a).mpr h⟩

def Chosen (ts us : List (List (Event (Pattern n) E))) (xs : List (Pattern n))
    (key : Pattern n → K) (anchor : List (Event (Pattern n) E)) (cap : Cap K)
    (schedule : Label (Pattern n) E Nat) :=
  ∀ q y, corpus (HistoryBranchAugment.add (ts++us) xs) (q++y) →
    ViewInterval.Can (corpus ts) (corpus us) key (fun _ => id) anchor cap (schedule q y)

theorem mixedPolicy (a : anchor∈ts)
    (h : Follows (union (corpus ts) (corpus us)) (labelAt (corpus ts) key anchor d) key cap p)
    (l : ∀ i, ViewInterval.Can (corpus ts) (corpus us) key (fun _ => id) anchor cap i → d≤i)
    (v : Chosen ts us xs key anchor cap schedule)
    (r : Pace (corpus (HistoryBranchAugment.add (ts++us) xs)) schedule) :
    Follows (corpus (HistoryBranchAugment.add (ts++us) xs)) (mixed (corpus ts) key anchor schedule)
      key cap (liftPolicy d p) := by
  have t := (unchanged (xs:=xs) a).mpr h
  unfold Chosen at v
  rw [show HistoryBranchAugment.add (ts++us) xs =
    ts++HistoryBranchAugment.add us xs by simp [HistoryBranchAugment.add],unite] at t r v ⊢
  apply (paced (L:=corpus ts) a t (fun q y m => l _ (v q y m)) r).mpr
  intro q x y m
  exact (ViewInterval.necessary (L:=corpus ts) a ((canAfter (xs:=xs) a).mpr (v _ _ m))).2 q x y m

#print axioms factor
#print axioms mixedPolicy
end HistoryViewRepair
end Envelope
