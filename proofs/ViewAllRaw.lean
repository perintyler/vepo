import ViewAllCriterion
namespace Envelope
namespace HistoryAllMenus
open HistoryMenuCatalog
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

open HistoryFaithRepair


open Cache.ViewProtected Cache.ViewMinimum HistoryBranchAdaptive
variable {ok : Pattern n → Bool} {J : Type} {second : Pattern n → J}


open Cache.ViewSample Cache.ViewSplit
variable {F : List Word → Pattern n → K} {rev : Bool}

attribute [local instance] bitDec

theorem forced (p : Represents f F) (a : AllCollisions xs F)
    (h : Sole f s t) (d : s≠t) : s∈xs ∧ t∈xs :=
  force (ok:=fun _ => false) p (fun w o _ => a w o) h d rfl rfl

theorem automatic (c : Channel f) (p : Represents f F)
    (l : ∀ s t, Required s t → s∈xs ∧ t∈xs) : AllCollisions xs F := by
  intro w o
  apply HistoryMenuCatalog.detect (ok:=fun _ => false) c p o
  · simp [Identified]
  exact fun s t _ _ r _ => l s t r

def Full (xs : List (Pattern n)) := ∀ s, s∈xs

theorem rawAll (i : Fin n) :
    AllCollisions xs (Raw n) ↔ Full xs := by
  constructor
  · intro h x
    have r : Required x (toggled x i) := .inl ⟨i,rfl⟩
    have d := Ne.symm (HistoryBranchLocal.ne r)
    exact (forced rawRep h ((HistoryBranchEdge.rawLaw d).mpr r) d).1
  exact fun h => automatic (rawChannel n) rawRep (fun s t _ => ⟨h s,h t⟩)

theorem raw :
    Every E rev xs ok (Raw n) ↔ Contains xs ok ∧ (Need rev ok → Full xs) := by
  rw [general (existsMenu (rawChannel n) rawRep ok)]
  apply and_congr_right
  intro a
  constructor
  · intro h b x
    obtain ⟨y,m⟩ := active b
    by_cases e : x=y
    · exact e.symm ▸ a y m
    have d : ∃ i, x i≠y i := by
      apply Classical.byContradiction
      intro z
      exact e (funext fun i => Classical.byContradiction fun l => z ⟨i,l⟩)
    obtain ⟨i,_⟩ := d
    exact (rawAll i).mp (h b) x
  exact fun h b => automatic (rawChannel n) rawRep (fun s t _ => ⟨h b s,h b t⟩)

#print axioms forced
#print axioms automatic
#print axioms rawAll
#print axioms raw
end HistoryAllMenus
end Envelope
