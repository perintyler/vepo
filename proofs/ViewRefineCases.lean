import ViewRefineMenu
namespace Envelope
namespace HistoryMenuChange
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

def acceptsBoth (ws : List Word) :=
  let k := encodeMenu ws
  [verify (some true) [oldPath] [substitute] k oldPath cost 4,
   verify (some true) [firstPath,otherPath] [suffixPath] k firstPath cost 4,
   verify (some true) [firstPath,otherPath] [] k firstPath cost 4]

theorem decisions :
    acceptsBoth coarse=[true,false,true] ∧ acceptsBoth fineMenu=[false,true,true] := by
  decide +kernel

theorem identifies (h : ws=coarse ∨ ws=fineMenu) :
    ∀ i : Nat, i≤1 → Identifies HistoryBranchRaw.raw (bits i) ws := by
  have o : LegalList 2 ws := h.elim (fun e => e.symm ▸ legalMenus.1)
    (fun e => e.symm ▸ legalMenus.2)
  have v : verify (some true) [firstPath,otherPath] [] (encodeMenu ws) firstPath cost 4=true := by
    rcases h with rfl|rfl <;> decide +kernel
  have a : firstPath∈[firstPath,otherPath] := by simp
  have g := ((HistoryFaithRepair.rawLaw a o cost).mp ((verifyLaw a).mp v)).2
  intro i k
  apply g
  have u : i=0 ∨ i=1 := by omega
  rcases u with rfl|rfl <;> simp [Numbering.hits,firstPath,otherPath,acq,use,Except.toOption]

theorem split :
    FaithGoal (some true) [oldPath] [substitute] (encodeMenu coarse) oldPath cost 4 ∧
    ¬ViewFirst.Possible (corpus [oldPath]) (corpus [substitute]) (encodeMenu fineMenu)
      oldPath cost := by
  have a : oldPath∈[oldPath] := by simp
  refine ⟨(verifyLaw a).mp (by decide +kernel),?_⟩
  intro h
  have v := (ViewFirst.law a).mpr h
  have b : ViewFirst.testAny [oldPath] [substitute] (encodeMenu fineMenu) oldPath cost=false :=
    by decide +kernel
  rw [b] at v
  cases v

theorem signal :
    FaithGoal (some true) [firstPath,otherPath] [suffixPath] (encodeMenu fineMenu) firstPath cost 4 ∧
    ¬ViewFirst.Possible (corpus [firstPath,otherPath]) (corpus [suffixPath]) (encodeMenu coarse)
      firstPath cost := by
  have a : firstPath∈[firstPath,otherPath] := by simp
  refine ⟨(verifyLaw a).mp (by decide +kernel),?_⟩
  intro h
  have v := (ViewFirst.law a).mpr h
  have b : ViewFirst.testAny [firstPath,otherPath] [suffixPath] (encodeMenu coarse)
      firstPath cost=false := by decide +kernel
  rw [b] at v
  cases v

#print axioms decisions
#print axioms identifies
#print axioms split
#print axioms signal
end HistoryMenuChange
end Envelope
