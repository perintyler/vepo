import ViewAdaptiveLaw
namespace Envelope
namespace HistoryAdaptiveSample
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
theorem transfer {h : Pattern n → Word → J}
    (c : Channel h) (b : ∀ w, Over (HistoryBranchClass.allowed n) w →
      ∀ s t, h s w=h t w ↔ f s w=f t w) [DecidableEq R] :
    Family f (Pair false) := by
  have r : Reads f := fun s t i =>
    (b _ (allowedPair i) s t).symm.trans (readOne c)
  have z (ws : List Word) (o : LegalList n ws) (x y : Pattern n) :
      EqualOn h x y ws ↔ EqualOn f x y ws :=
    ⟨fun p w m => (b w (o w m) x y).mp (p w m),
      fun p w m => (b w (o w m) x y).mpr (p w m)⟩
  refine ⟨r,fun _ _ p => Ne.symm (HistoryBranchLocal.ne p.1),?_,?_⟩
  · intro x y p
    rcases p.1 with ⟨i,rfl⟩|q
    · exact isolate r _ _
    obtain ⟨ws,o,l⟩ := above c (.inr q) (.inl q)
    refine ⟨fixed ws,fun u => by rw [fixedRoute];exact o,?_⟩
    intro u v
    rw [path,fixedRoute,← z ws o,l]
  intro x y ws o d e
  apply Classical.byContradiction
  intro a
  have k : Identifies h x ws := by
    apply HistoryBranchLocal.sufficient c.chain (A:=Required x) (fun _ => id) ws o
    exact fun u m l => (a ⟨u,⟨m,by simp⟩,(z _ o _ _).mp l⟩).elim
  exact d (k y ((z _ o _ _).mpr e)).symm

theorem rawFamily : Family (n:=n) rawBit (Pair false) :=
  transfer (rawChannel n) (fun _ o _ _ => rawSame o)

theorem jointFamily : Family (n:=n) bothBits (Pair false) :=
  transfer (jointChannel n) (fun _ o _ _ => jointSame o)

theorem same :
    Against E rev limited xs ok (n:=n) rawBit ↔ Against U rev limited xs ok bothBits := by
  rw [law rawFamily,law jointFamily]

theorem identifying :
    Against E rev true xs ok (n:=n) bothBits ↔ HistoryMenuCatalog.select rev false ok ⊆ xs := by
  rw [law jointFamily,← HistoryMenuCatalog.inclusion (E:=E),HistoryMenuCatalog.law]
  rfl

theorem full :
    Against E rev false xs ok (n:=n) bothBits ↔ HistoryAllMenus.sample rev false ok ⊆ xs := by
  rw [law jointFamily,← HistoryAllMenus.inclusion (E:=E),HistoryAllMenus.law]
  apply and_congr_right
  intro a
  constructor
  · intro h m x
    obtain ⟨y,q⟩ := HistoryMenuCatalog.active m
    by_cases p : x=y
    · exact p.symm ▸ a y q
    have l : ∃ i, x i≠y i := by
      apply Classical.byContradiction
      intro b
      exact p (funext fun i => Classical.byContradiction fun d => b ⟨i,d⟩)
    obtain ⟨i,_⟩ := l
    exact (h m x (toggled x i) rfl rfl ⟨.inl ⟨i,rfl⟩,by simp⟩).1
  exact fun h m x y _ _ _ => ⟨h m x,h m y⟩

#print axioms transfer
#print axioms rawFamily
#print axioms jointFamily
#print axioms same
#print axioms identifying
#print axioms full
end HistoryAdaptiveSample
end Envelope
