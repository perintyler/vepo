import ViewReducedSparse
namespace Envelope
namespace HistoryReducedPair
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

open HistoryBranchSupport
theorem endpoints (e : profile (sparse s i) u=profile (sparse s i) v)
    (d : clean u (identify s i)≠clean v (identify s i)) :
    Ends s (toggled s i) u v := by
  have p : u≠v := fun a => d (congrArg (fun x => clean x (identify s i)) a)
  have a : ∀ j, j≠i → u j=s j := by
    cases b : clean u (identify s i)
    · have z : clean v (identify s i)=true := by
        cases l : clean v (identify s i)
        · exact (d (b.trans l.symm)).elim
        rfl
      exact fun j m => (off e m).trans
        (context (HistoryBranchSupport.contains e p) z j m)
    exact context (HistoryBranchSupport.contains e.symm (Ne.symm p)) b
  by_cases r : s=u
  · subst u
    exact .inl ⟨rfl,HistoryBranchSupport.flip e.symm (Ne.symm p)⟩
  have z := flipOnly (s:=s) (t:=u) (fun j l => (a j l).symm) r
  have t := HistoryBranchSupport.flip e.symm (Ne.symm p)
  right
  refine ⟨z,?_⟩
  rw [t,z]
  funext j
  by_cases d : j=i <;> simp [toggled,d]

def splitMenu (s : Pattern n) (i : Fin n) := identify s i :: sparse s i

theorem splitIff :
    (profile (sparse s i) u=profile (sparse s i) v ∧
    profile (splitMenu s i) u≠profile (splitMenu s i) v) ↔ Ends s (toggled s i) u v := by
  have m (x y : Pattern n) :
      profile (splitMenu s i) x=profile (splitMenu s i) y ↔
        clean x (identify s i)=clean y (identify s i) ∧
        profile (sparse s i) x=profile (sparse s i) y := by simp [profile,splitMenu]
  rw [Ne,m]
  constructor
  · exact fun h => endpoints h.1 (fun e => h.2 ⟨e,h.1⟩)
  rintro (⟨rfl,rfl⟩|⟨rfl,rfl⟩)
  · exact ⟨(hard _ _).symm,fun b => picks _ _ b.1⟩
  exact ⟨hard _ _,fun b => picks _ _ b.1.symm⟩

theorem safeSplit (p : Free ok s i) : Identified ok (profile (splitMenu s i)) := by
  intro x m y e
  exact safe p x m y (List.cons.inj e).2

theorem admissible (a : Identified (exempt limited ok) (profile gs)) :
    Allow limited ok (Reduced n) (HistoryBranchHierarchy.words gs) := by
  obtain ⟨o,e⟩ := wordList gs
  refine ⟨o,fun h => ?_⟩
  rw [Reduced,e]
  exact fun x m => a x (by simp [exempt,h,m])

theorem compulsory (a : Reflects xs (Allow limited ok (Reduced n)) (Reduced n))
    (p : Free (exempt limited ok) s i) : s∈xs := by
  have l := a _ (admissible (safe p)) _ (admissible (safeSplit p))
  rw [Reduced,Reduced,(wordList _).2,(wordList _).2] at l
  apply Classical.byContradiction
  intro z
  have b : OnSample xs (profile (sparse s i)) (profile (splitMenu s i)) := by
    intro x m y q e
    apply Classical.byContradiction
    intro d
    rcases splitIff.mp ⟨e,d⟩ with ⟨u,_⟩|⟨_,u⟩
    · exact z (u ▸ m)
    exact z (u ▸ q)
  have t := (splitIff (s:=s) (i:=i) (u:=s) (v:=toggled s i)).mpr (.inl ⟨rfl,rfl⟩)
  exact t.2 (l b _ _ t.1)

#print axioms endpoints
#print axioms splitIff
#print axioms safeSplit
#print axioms admissible
#print axioms compulsory
end HistoryReducedPair
end Envelope
