import ViewJointBasisPad
namespace Envelope
namespace HistoryJointBasis
open HistoryPrincipal
open HistoryMaximal
open HistoryFiniteComparison
open HistoryClassBasis
open HistoryAdaptiveStatic
open HistoryAdaptiveFocus
open HistoryAdaptiveCell
open HistoryTripleSample
open HistoryAdaptiveFiber
open HistoryAdaptiveReduced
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

variable {dest : Script J} {k₁ : Pattern n → K} {k₂ : Pattern n → J}


variable {pool ref : List Word} {z : Pattern n}

variable {table : Pattern n → Option (Pattern n)}

variable {top : Script R}

variable {obs : Pattern n → Word → Bool}
def poolFor (n : Nat) := (cube n).map simple ++ (cube n).map padded

theorem legal (n : Nat) : LegalList n (poolFor n) := by
  intro w m
  rcases List.mem_append.mp m with h|h
  · obtain ⟨g,_,rfl⟩ := List.mem_map.mp h
    exact HistoryBranchTest.permitted _ _
  obtain ⟨g,_,rfl⟩ := List.mem_map.mp h
  exact HistoryBranchTest.permitted _ _

theorem complementCone (s z : Pattern n) :
    clean s (fun i => !z i)=true ↔ Cone z false s := by
  rw [zeros]
  simp [Cone]

theorem complete (n : Nat) : HistoryClassBasis.Complete (n:=n) bothBits (poolFor n) := by
  refine ⟨legal n,fun w o s z d => ?_⟩
  have mem (g : Pattern n) : simple g∈poolFor n :=
    List.mem_append_left _ (List.mem_map_of_mem (HistoryBranchMask.listed g))
  by_cases a : reducedBit s w=reducedBit z w
  case neg =>
    refine ⟨simple (extract n w),mem _,fun e => a ((simpleEq ..).mp e),fun x p =>
      (simpleEq ..).mpr (congrArg Prod.snd (p w (by simp)))⟩
  have b : rawBit s w≠rawBit z w := fun h => d (Prod.ext h a)
  have dirtyS : reducedBit s w=false :=
    Bool.eq_false_iff.mpr fun h => b (cleanRaw h (a.symm.trans h))
  have u := avoid (rawFalling n) o b
  have k (x : Pattern n) (e : bothBits s w=bothBits x w) : ¬Cone z (rawBit s w) x := by
    have q : rawBit s w=rawBit x w := congrArg Prod.fst e
    rw [q]
    exact avoid (rawFalling n) o (fun r => b (q.trans r))
  cases h : rawBit s w
  · rw [h] at u k
    let g := fun i => !z i
    have r : clean z g=true := (complementCone z z).mpr (fun _ e => e)
    have l : clean s g=false := Bool.eq_false_iff.mpr fun p => u ((complementCone s z).mp p)
    refine ⟨simple g,mem _,?_,fun x p => (simpleEq ..).mpr ?_⟩
    · rw [Ne,simpleEq,l,r]
      simp
    exact l.trans (Bool.eq_false_iff.mpr fun m => k x (p w (by simp)) ((complementCone x z).mp m)).symm
  rw [h] at u k
  have m : positive z≠[] := by
    intro l
    exact u fun i e => (List.not_mem_nil (l ▸ (show i∈positive z by simp [positive,e]))).elim
  have p := (padRaw s z m).mpr u
  refine ⟨padded z,List.mem_append_right _ (List.mem_map_of_mem (HistoryBranchMask.listed z)),?_,?_⟩
  · intro e
    exact (padRaw z z m).mp ((congrArg Prod.fst e).symm.trans p) (fun _ q => q)
  intro x y
  have e := y w (by simp)
  have r : reducedBit x w=false := (congrArg Prod.snd e).symm.trans dirtyS
  exact Prod.ext (p.trans ((padRaw x z m).mpr (k x e)).symm)
    ((padDirty m dirtyS).trans (padDirty m r).symm)

#print axioms legal
#print axioms complementCone
#print axioms complete
end HistoryJointBasis
end Envelope
