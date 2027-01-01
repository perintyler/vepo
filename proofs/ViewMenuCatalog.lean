import ViewProtectedIdentity
namespace Envelope
namespace HistoryMenuCatalog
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

@[instance_reducible] def bitDec : DecidableEq (Pattern n) := fun s t =>
  if h : HistoryGroupPanel.pack s=HistoryGroupPanel.pack t then
    isTrue (by
      funext i
      rw [← HistoryGroupPanel.recover s i,← HistoryGroupPanel.recover t i,h])
  else isFalse (fun e => h (congrArg HistoryGroupPanel.pack e))

attribute [local instance] bitDec

def Represents (f : Pattern n → Word → R) (F : List Word → Pattern n → K) :=
  ∀ ws, LegalList n ws → ∀ s t, EqualOn f s t ws ↔ F ws s=F ws t

def Need (rev : Bool) (ok : Pattern n → Bool) :=
  if rev then Multiple ok else ∃ x, ok x=true

def ValidMenus (E : Type) (rev : Bool) (xs : List (Pattern n)) (ok : Pattern n → Bool)
    [DecidableEq K] (F : List Word → Pattern n → K) :=
  ∀ ws, LegalList n ws → Identified ok (F ws) →
    if rev then Uniform E xs ok id (F ws) else Uniform E xs ok (F ws) id

def DetectAll (xs : List (Pattern n)) (ok : Pattern n → Bool)
    (F : List Word → Pattern n → K) :=
  ∀ ws, LegalList n ws → Identified ok (F ws) → Detects xs (F ws)

theorem active (v : Need rev ok) : ∃ x, ok x=true := by
  unfold Need at v
  split at v
  · obtain ⟨x,_,m,_⟩ := v
    exact ⟨x,m⟩
  exact v

theorem existsMenu (c : Channel f) (p : Represents f F) (ok : Pattern n → Bool) :
    ∃ ws, LegalList n ws ∧ Identified ok (F ws) := by
  let l := (List.finRange n).map pairWord
  have o : LegalList n l := by
    intro w m
    obtain ⟨i,_,rfl⟩ := List.mem_map.mp m
    exact allowedPair i
  refine ⟨l,o,?_⟩
  intro x _ y b
  funext i
  exact ((readOne c).mp ((p l o x y).mpr b (pairWord i)
    (List.mem_map.mpr ⟨i,List.mem_finRange _,rfl⟩))).symm

theorem criterion [DecidableEq K] (c : Channel f) (p : Represents f F) :
    ValidMenus E rev xs ok F ↔ Contains xs ok ∧ (Need rev ok → DetectAll xs ok F) := by
  have h (w) (a : Identified ok (F w)) :
      (if rev then Uniform E xs ok id (F w) else Uniform E xs ok (F w) id) ↔
        Contains xs ok ∧ (Need rev ok → Detects xs (F w)) := by
    cases rev
    · exact ViewProtected.forward a
    exact ViewProtected.reverse a
  obtain ⟨w,o,a⟩ := existsMenu c p ok
  exact ⟨fun r => ⟨((h w a).mp (r w o a)).1,fun b u l i => ((h u i).mp (r u l i)).2 b⟩,
    fun r u l i => (h u i).mpr ⟨r.1,fun b => r.2 b u l i⟩⟩

#print axioms active
#print axioms existsMenu
#print axioms criterion
end HistoryMenuCatalog
end Envelope
