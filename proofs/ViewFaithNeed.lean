import ViewRepairCases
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

def SafeOn (ts : List (List (Event (Pattern n) E))) (key : Pattern n → K)
    (xs : List (Pattern n)) :=
  ∀ x∈Numbering.hits ts, ∀ y∈entries ts ++ xs, key x=key y → x=y

theorem exactKey :
    SafeOn ts key xs ↔
    Recode.Faithful (corpus (HistoryBranchAugment.add ts xs)) id key := by
  obtain ⟨a,b⟩ := HistoryBranchAugment.stable ts xs
  constructor
  · intro h
    refine ⟨fun _ _ _ _ e => congrArg key e,?_⟩
    intro x v y r e
    have u := Numbering.hit.mpr v
    have t := Numbering.got.mpr r
    rw [a] at u
    rw [b] at t
    exact (h x u y t e.symm).symm
  intro h x u y t e
  rw [← a] at u
  rw [← b] at t
  exact (h.2 _ (Numbering.hit.mp u) _ (Numbering.got.mp t) e.symm).symm

theorem weaker (s : xs⊆ys) (h : SafeOn ts key ys) : SafeOn ts key xs := by
  intro x m y r
  exact h _ m _ (List.mem_append.mpr ((List.mem_append.mp r).imp id (fun w => s w)))

def FaithGoal (mode : Option Bool) (ts us : List (List (Event (Pattern n) E)))
    (key : Pattern n → K) (anchor : List (Event (Pattern n) E)) (cap : Cap K) (b : Nat) :=
  ∃ xs : List (Pattern n), xs.length≤b ∧
    HistoryBranchDiagnosis.passes mode (HistoryBranchAugment.add (ts++us) xs)=true ∧
    Recode.Faithful (corpus (HistoryBranchAugment.add (ts++us) xs)) id key ∧
    ∃ d p, Follows (corpus (HistoryBranchAugment.add (ts++us) xs))
      (labelAt (corpus ts) key anchor d) key cap p

theorem required (a : anchor∈ts) :
    FaithGoal mode ts us key anchor cap b ↔
      Goal mode ts us key anchor cap b ∧ SafeOn (ts++us) key (needs mode (ts++us)) := by
  constructor
  · rintro ⟨xs,l,r,h,p⟩
    exact ⟨⟨xs,l,r,p⟩,weaker ((addition _ _ _).mp r) (exactKey.mpr h)⟩
  rintro ⟨g,h⟩
  obtain ⟨z,d,p,t⟩ := (factor a).mp g
  exact ⟨_,(HistoryBranchRepair.budget _ _ _).mp z,(addition _ _ _).mpr (fun _ m => m),
    exactKey.mp h,d,p,(unchanged a).mpr t⟩

theorem minimum (a : anchor∈ts) :
    FaithGoal mode ts us key anchor cap b ↔
      Goal mode ts us key anchor cap b ∧ SafeOn (ts++us) key (solve mode (ts++us) b).2 := by
  rw [required a]
  apply and_congr_right
  intro g
  have v := (HistoryBranchRepair.law _ _ _).mpr ((factor a).mp g).1
  exact ⟨weaker (quality _ _ _).2,
    weaker ((addition _ _ _).mp (HistoryBranchRepair.success v).2.1)⟩

#print axioms exactKey
#print axioms weaker
#print axioms required
#print axioms minimum
end HistoryFaithRepair
end Envelope
