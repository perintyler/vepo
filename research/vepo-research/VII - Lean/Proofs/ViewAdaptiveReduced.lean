import ViewAdaptiveApply
namespace Envelope
namespace HistoryAdaptiveReduced
open HistoryAdaptiveSample
open HistoryMenuPair
open HistoryTopMenu
open HistoryAllMenus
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


variable {gs : List (Pattern n)}

variable {allowed : List Word → Prop} {limited jnt : Bool} {vs' : List Word}


variable {tree : Transcript.Tree Word R Unit} {g' : Pattern n → Word → J}

variable {rel : Pattern n → Pattern n → Prop}
def reducedBit (x : Pattern n) (w : Word) := clean x (extract n w)
def Adjacent (s t : Pattern n) := ∃ i, t=toggled s i

theorem reduceEq :
    EqualOn reducedBit s t ws ↔ profile (ws.map (extract n)) s=profile (ws.map (extract n)) t := by
  simp only [profile,List.map_map,List.map_inj_left,Function.comp_def,reducedBit,EqualOn]

theorem reducedReads : Reads (n:=n) reducedBit := by
  intro x y i
  have b : extract n (pairWord i)=HistoryBranchJoint.point i := by
    funext j
    simp [extract,pairWord,HistoryBranchJoint.point,Fin.ext_iff,show j.val≠n+1 by omega]
  rw [reducedBit,reducedBit,b,Bool.eq_iff_iff,zeros,zeros]
  simp [HistoryBranchJoint.point]

theorem family : Family (n:=n) reducedBit Adjacent := by
  refine ⟨reducedReads,?_,?_,?_⟩
  · rintro x _ ⟨i,rfl⟩
    exact Ne.symm (flipNe x i)
  · rintro x _ ⟨i,rfl⟩
    exact isolate reducedReads x i
  intro x y ws _ d e
  apply Classical.byContradiction
  intro z
  have a : Local (ws.map (extract n)) x := by
    intro i h
    exact z ⟨_,⟨i,rfl⟩,reduceEq.mpr h.symm⟩
  exact d ((singleChanges.mp a) y (reduceEq.mp e).symm).symm

theorem rawStronger :
    Against E rev limited xs ok (n:=n) rawBit → Against U rev limited xs ok reducedBit := by
  rw [HistoryAdaptiveSample.law rawFamily,HistoryAdaptiveSample.law family]
  exact fun h => ⟨h.1,fun z x y a b u => h.2 z x y a b ⟨.inl u,by simp⟩⟩

#print axioms reduceEq
#print axioms reducedReads
#print axioms family
#print axioms rawStronger
end HistoryAdaptiveReduced
end Envelope
