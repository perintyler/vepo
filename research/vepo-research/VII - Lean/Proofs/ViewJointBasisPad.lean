import ViewJointBasisClean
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
def copies (l : List (Fin n)) : Nat → List (Fin n)
  | 0 => []
  | k+1 => l ++ copies l k

theorem repeatCount (l : List (Fin n)) (s : Pattern n) (k : Nat) :
    ((copies l k).filter s).length=k*(l.filter s).length := by
  induction k with
  | zero => simp [copies]
  | succ k ih => simp [copies,List.filter_append,ih,Nat.succ_mul,Nat.add_comm]

def padded (z : Pattern n) :=
  HistoryBranchTest.scan (List.finRange n ++ copies (positive z) (n+1))
    ((n+1)*(positive z).length)

theorem padRaw (s z : Pattern n) (h : positive z≠[]) :
    rawBit s (padded z)=true ↔ ¬Cone z true s := by
  have m : (n+1)*(positive z).length≠0 :=
    Nat.mul_ne_zero (by omega) (by simpa using h)
  obtain ⟨i,p⟩ := List.exists_mem_of_ne_nil _ h
  have a := List.mem_finRange i
  have o : (List.finRange n ++ copies (positive z) (n+1))≠[] :=
    List.ne_nil_of_mem (List.mem_append_left _ a)
  have e : Cone z true s ↔ ¬((positive z).filter s).length<(positive z).length := by
    rw [HistoryBranchTest.fullSide]
    simp [Cone,positive]
  rw [HistoryBranchCorpus.compute,padded,HistoryBranchTest.threshold s o m,List.filter_append,
    List.length_append,repeatCount,e,Decidable.not_not]
  have b := List.length_filter_le s (List.finRange n)
  rw [List.length_finRange] at b
  constructor
  · intro q
    exact Nat.lt_of_not_ge fun d => by
      have := Nat.mul_le_mul_left (n+1) d
      omega
  intro q
  have u := Nat.mul_le_mul_left (n+1) q
  rw [Nat.mul_succ] at u
  omega

theorem padDirty (h : positive z≠[]) (p : reducedBit s w=false) :
    reducedBit s (padded z)=false := by
  have m : (n+1)*(positive z).length≠0 :=
    Nat.mul_ne_zero (by omega) (by simpa using h)
  have e (i : Fin n) : extract n (padded z) i=true :=
    decide_eq_true ⟨HistoryBranchTest.contains.mpr (.inr ⟨m,rfl⟩),
      HistoryBranchTest.contains.mpr (.inl ⟨i,List.mem_append_left _ (List.mem_finRange i),rfl⟩)⟩
  exact Bool.eq_false_iff.mpr fun a => Bool.false_ne_true
    (p.symm.trans ((zeros _ _).mpr (fun i _ => (zeros _ _).mp a i (e i))))

theorem simpleEq (s t g : Pattern n) :
    bothBits s (simple g)=bothBits t (simple g) ↔ clean s g=clean t g := by
  by_cases h : positive g=[]
  · have e (x : Pattern n) : clean x g=true := by
      apply (zeros _ _).mpr
      intro i b
      have u : i∈positive g := by simp [positive,b]
      exact (List.not_mem_nil (h ▸ u)).elim
    have u (x : Pattern n) : reducedBit x (simple g)=true := by rw [reducedBit,simpleSupport,e]
    rw [bothBits,bothBits,cleanRaw (u s) (u t),simpleSupport,e,e]
    simp
  rw [simpleRead s g h,simpleRead t g h]
  simp

#print axioms repeatCount
#print axioms padRaw
#print axioms padDirty
#print axioms simpleEq
end HistoryJointBasis
end Envelope
