import ViewCanonical
namespace Envelope
namespace HistoryCanonical
open HistoryJointBasis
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

variable {b' : Bool} {v' : Word}
def row (obs : Pattern n → Word → Bool) (w : Word) := (cube n).map (fun x => obs x w)
def needed (obs : Pattern n → Word → Bool) (w : Word) :=
  (cube n).any fun x => (cube n).any fun y => obs x w != obs y w

theorem needIff : needed obs w=true ↔ Proper obs w := by
  simp [needed,Proper,HistoryBranchMask.listed]

theorem rowsEq : row obs w=row obs v' ↔ ∀ x, obs x w=obs x v' := by
  simp [row,List.map_inj_left,HistoryBranchMask.listed]

def Standard (obs : Pattern n → Word → Bool) (ref : List Word) :=
  HistoryClassBasis.Complete obs ref ∧ Falling obs ∧ ∀ w∈ref, Shape obs w

def targets (obs : Pattern n → Word → Bool) (ref : List Word) :=
  (ref.filter (needed obs)).map (row obs)

theorem characterization (s : Standard obs ref) (o : LegalList n pool) :
    HistoryClassBasis.Complete obs pool ↔ targets obs ref ⊆ pool.map (row obs) := by
  constructor
  · intro a x m
    obtain ⟨w,h,rfl⟩ := List.mem_map.mp m
    obtain ⟨p,g⟩ := List.mem_filter.mp h
    obtain ⟨v,t,e⟩ := forced s.2.1 (s.1.1 w p) (s.2.2 w p) (needIff.mp g) a
    exact List.mem_map.mpr ⟨v,t,(rowsEq.mpr e).symm⟩
  intro h
  apply (HistoryClassBasis.transitive s.1 o).mpr
  intro w p x z d
  have m : row obs w∈targets obs ref :=
    List.mem_map.mpr ⟨w,List.mem_filter.mpr ⟨p,needIff.mpr ⟨x,z,d⟩⟩,rfl⟩
  obtain ⟨v,q,e⟩ := List.mem_map.mp (h m)
  have l := rowsEq.mp e
  exact ⟨v,q,by rwa [l,l],fun y a => (l x).trans ((a w (by simp)).trans (l y).symm)⟩

theorem rawStandard (n : Nat) : Standard (n:=n) rawBit (rawPool n) := by
  refine ⟨rawComplete n,rawFalling n,fun w m => ?_⟩
  obtain ⟨z,_,p⟩ := List.mem_flatMap.mp m
  have b : ∃ b, w∈HistoryBranchTest.queries z b :=
    (List.mem_append.mp p).elim (fun h => ⟨false,h⟩) (fun h => ⟨true,h⟩)
  obtain ⟨k,h⟩ := b
  have t : HistoryBranchTest.queries z k=[w] := by
    simp only [HistoryBranchTest.queries] at h ⊢
    split at h
    · cases h
    next u => simp [u,List.mem_singleton.mp h]
  refine ⟨z,k,fun x => ?_⟩
  have u := HistoryBranchTest.group z x k
  rw [← rawSame (rawLegal n w m)]
  simpa [t,Cone] using u

theorem redStandard (n : Nat) : Standard (n:=n) reducedBit (reducedPool n) := by
  refine ⟨reducedComplete n,fun _ _ _ _ a => HistoryBranchLocal.down a,fun w _ => ?_⟩
  let z : Pattern n := fun i => !(extract n w i)
  have r : reducedBit z w=true := (zeros _ _).mpr (fun i m => by simp [z,m])
  refine ⟨z,false,fun x => ?_⟩
  rw [r,eq_comm,reducedBit,zeros]
  simp [Cone,z]

#print axioms needIff
#print axioms rowsEq
#print axioms characterization
#print axioms rawStandard
#print axioms redStandard
end HistoryCanonical
end Envelope
