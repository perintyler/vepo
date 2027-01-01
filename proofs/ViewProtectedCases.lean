import ViewProtectedMenu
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

open HistoryMenuChange

def permit (both : Bool) (x : Pattern 2) := !(x 1) && (both || !(x 0))

theorem authorized {both : Bool} (h : ws=coarse ∨ ws=fineMenu) :
    Identified (permit both) (encodeMenu ws) := by
  have o := h.elim (fun e => e.symm ▸ legalMenus.1) (fun e => e.symm ▸ legalMenus.2)
  apply (HistoryProtectedMenu.raw o).mpr
  intro x m
  have b := HistoryBranchMask.listed x
  change x∈[bits 0,bits 1,bits 2,bits 3] at b
  simp only [List.mem_cons,List.not_mem_nil,or_false] at b
  rcases b with rfl|rfl|rfl|rfl
  · exact identifies h 0 (by decide)
  · exact identifies h 1 (by decide)
  · change false=true at m
    cases m
  change false=true at m
  cases m

def sizes (both : Bool) :=
  let a := encodeMenu coarse
  let b := encodeMenu fineMenu
  let size (f g : Pattern 2 → List Bool) :=
    (ViewMinimum.shortest (cube 2) (permit both) f g).length
  [size a a,size a b,size b a,size b b]

theorem values : sizes false=[1,3,1,1] ∧ sizes true=[2,4,4,2] := by
  decide +kernel

theorem contrast :
    ¬Stable (permit false) (encodeMenu coarse) (encodeMenu fineMenu) ∧
    Stable (permit false) (encodeMenu fineMenu) (encodeMenu coarse) ∧
    ¬Stable (permit true) (encodeMenu coarse) (encodeMenu fineMenu) ∧
    ¬Stable (permit true) (encodeMenu fineMenu) (encodeMenu coarse) := by
  have a (b) := authorized (both:=b) (ws:=coarse) (.inl rfl)
  have z (b) := authorized (both:=b) (ws:=fineMenu) (.inr rfl)
  refine ⟨(cubeSize (a false) (z false)).2.mpr ?_,(cubeSize (z false) (a false)).1.mpr ?_,
    (cubeSize (a true) (z true)).2.mpr ?_,(cubeSize (z true) (a true)).2.mpr ?_⟩ <;>
    decide +kernel

#print axioms authorized
#print axioms values
#print axioms contrast
end HistoryProtectedMenu
end Envelope
