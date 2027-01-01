import ViewProtectedSize
namespace Envelope
namespace HistoryProtectedMenu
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

theorem raw (o : LegalList n ws) :
    Identified ok (replies rawBit ws) ↔
      ∀ x, ok x=true → Identifies HistoryBranchRaw.raw x ws := by
  exact ⟨fun h x m y v => h x m y ((rawBitLaw o).mp v),
    fun h x m y v => h x m y ((rawBitLaw o).mpr v)⟩

theorem joint (o : LegalList n ws) :
    Identified ok (replies bothBits ws) ↔
      ∀ x, ok x=true → Identifies answer x ws := by
  exact ⟨fun h x m y v => h x m y ((bitLaw o).mp v),
    fun h x m y v => h x m y ((bitLaw o).mpr v)⟩

theorem reduced (o : LegalList n ws) :
    Identified ok (profile (ws.map (extract n))) ↔
      ∀ x, ok x=true → Identifies answers x ws := by
  exact ⟨fun h x m y v => h x m y ((HistoryBranchHierarchy.equal o).mp v),
    fun h x m y v => h x m y ((HistoryBranchHierarchy.equal o).mpr v)⟩

theorem cubeSize [DecidableEq K] [DecidableEq J] (a : Identified ok key)
    (b : Identified ok second) :
    (Stable ok key second ↔
      (shortest (cube n) ok key second).length=((cube n).filter ok).length) ∧
    (¬Stable ok key second ↔
      (shortest (cube n) ok key second).length=((cube n).filter ok).length+2) :=
  ViewProtected.law (HistoryBranchAugment.once n) HistoryBranchMask.listed a b

theorem cubeOptimal [DecidableEq K] [DecidableEq J] (E U : Type) :
    ViewSample.Uniform E (shortest (cube n) ok key second) ok key second ∧
      ∀ l, ViewSample.Uniform U l ok key second →
        (shortest (cube n) ok key second).length≤l.length :=
  ViewMinimum.global HistoryBranchMask.listed

#print axioms raw
#print axioms joint
#print axioms reduced
#print axioms cubeSize
#print axioms cubeOptimal
end HistoryProtectedMenu
end Envelope
