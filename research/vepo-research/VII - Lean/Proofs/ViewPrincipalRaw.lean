import ViewPrincipal
namespace Envelope
namespace HistoryPrincipal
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
def rawPool (n : Nat) := (cube n).flatMap fun z =>
  HistoryBranchTest.queries z false ++ HistoryBranchTest.queries z true

theorem rawLegal (n : Nat) : LegalList n (rawPool n) := by
  intro w m
  obtain ⟨z,_,h⟩ := List.mem_flatMap.mp m
  exact (List.mem_append.mp h).elim (HistoryBranchTest.safe z false w)
    (HistoryBranchTest.safe z true w)

theorem rawFalling (n : Nat) : Falling (n:=n) rawBit :=
  fun _ _ _ _ a e => (HistoryBranchCorpus.compute _ _).mpr
    (HistoryBranchRaw.antitone a ((HistoryBranchCorpus.compute _ _).mp e))

theorem rawPrincipal (n : Nat) : Principal (n:=n) rawBit (rawPool n) := by
  intro z b s d
  have g (x : Pattern n) :
      EqualOn rawBit z x (HistoryBranchTest.queries z b) ↔ Cone z b x := by
    rw [← show (∀ w∈HistoryBranchTest.queries z b,
      HistoryBranchRaw.raw z w=HistoryBranchRaw.raw x w) ↔ Cone z b x from
      HistoryBranchTest.group z x b]
    exact ⟨fun h w m => (rawSame (HistoryBranchTest.safe _ _ w m)).mpr (h w m),
      fun h w m => (rawSame (HistoryBranchTest.safe _ _ w m)).mp (h w m)⟩
  obtain ⟨v,m,_⟩ := HistoryClassBasis.witness (fun e => d ((g s).mp e))
  have l : HistoryBranchTest.queries z b=[v] := by
    simp only [HistoryBranchTest.queries] at m ⊢
    split at m
    · cases m
    next h => simp [h,List.mem_singleton.mp m]
  refine ⟨v,List.mem_flatMap.mpr ⟨z,HistoryBranchMask.listed _,?_⟩,fun x => ?_⟩
  · cases b
    · exact List.mem_append_left _ m
    exact List.mem_append_right _ m
  simpa [l,EqualOn] using g x

theorem rawComplete (n : Nat) : HistoryClassBasis.Complete (n:=n) rawBit (rawPool n) :=
  complete (rawLegal n) (rawFalling n) (rawPrincipal n)

theorem rawIDs (n : Nat) : HistoryClassBasis.Complete (n:=n) HistoryBranchRaw.raw (rawPool n) :=
  change (fun _ o _ _ => (rawSame o).symm) (rawComplete n)

def reducedPool (n : Nat) := HistoryBranchHierarchy.words (cube n)

theorem reducedComplete (n : Nat) : HistoryClassBasis.Complete (n:=n) reducedBit (reducedPool n) := by
  apply HistoryClassBasis.copy (HistoryBranchHierarchy.wordList _).1
  intro w _
  refine ⟨HistoryBranchWord.sites (positive (extract n w)),List.mem_map_of_mem
    (HistoryBranchMask.listed _),fun s => ?_⟩
  rw [reducedBit,reducedBit,HistoryBranchHierarchy.lift]

theorem reducedIDs (n : Nat) : HistoryClassBasis.Complete (n:=n) answers (reducedPool n) :=
  change (fun _ o _ _ => (HistoryBranchClass.law _ _ o).symm) (reducedComplete n)

#print axioms rawLegal
#print axioms rawFalling
#print axioms rawPrincipal
#print axioms rawComplete
#print axioms rawIDs
#print axioms reducedComplete
#print axioms reducedIDs
end HistoryPrincipal
end Envelope
