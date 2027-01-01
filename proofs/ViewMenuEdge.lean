import ViewMenuCatalog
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

attribute [local instance] bitDec

def Endpoints (xs : List (Pattern n)) (ok : Pattern n → Bool)
    (rel : Pattern n → Pattern n → Prop) :=
  ∀ s t, ok s=false → ok t=false → rel s t → s∈xs ∧ t∈xs

theorem force (p : Represents f F) (a : DetectAll xs ok F) (h : Sole f s t)
    (d : s≠t) (u : ok s=false) (v : ok t=false) : s∈xs ∧ t∈xs := by
  obtain ⟨ws,o,b⟩ := h
  have i : Identified ok (F ws) := by
    intro x m y r
    rcases (b x y).mp ((p ws o x y).mpr r) with e|⟨e,_⟩|⟨e,_⟩
    · exact e.symm
    · simp [e,u] at m
    simp [e,v] at m
  apply Classical.byContradiction
  intro z
  have g : Distinguishes xs (F ws) := by
    intro x m y l r
    rcases (b x y).mp ((p ws o x y).mpr r) with e|⟨rfl,rfl⟩|⟨rfl,rfl⟩
    · exact e
    · exact (z ⟨m,l⟩).elim
    exact (z ⟨l,m⟩).elim
  exact d (a ws o i g s t ((p ws o s t).mp ((b s t).mpr (.inr (.inl ⟨rfl,rfl⟩)))))

theorem detect (c : Channel f) (p : Represents f F)
    (o : LegalList n ws) (a : Identified ok (F ws))
    (l : ∀ s t, ok s=false → ok t=false → Required s t →
      EqualOn f s t ws → s∈xs ∧ t∈xs) : Detects xs (F ws) := by
  intro h x y e
  symm
  apply HistoryBranchLocal.sufficient c.chain (A:=Required x) (fun _ => id) ws o _ y
    ((p ws o x y).mpr e)
  intro t r b
  have m := (p ws o x t).mp b
  cases u : ok x
  · cases v : ok t
    · obtain ⟨j,k⟩ := l x t u v r b
      exact (h x j t k m).symm
    exact (a t v x m.symm).symm
  exact a x u t m

#print axioms force
#print axioms detect
end HistoryMenuCatalog
end Envelope
