import BranchEdgeLaw
namespace Envelope
namespace HistoryBranchCorpus
open HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {ws : List Word} {u v : Pattern n}
variable {A : Pattern n → Prop} {j : Fin n}

variable {k : Fin n} {l : List (Fin n)} {d : Nat}

open Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence
  Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder
  Cache.Compile Cache.BudgetCompare
variable {E O U : Type} {ts : List (List (Event (Pattern n) E))}

def replies (f : Pattern n → Word → R) (ws : List Word) (s : Pattern n) :=
  ws.map (f s)

def Fits (ts : List (List (Event (Pattern n) E))) (f : Pattern n → Word → R) (ws : List Word) :=
  ∀ s∈Numbering.hits ts, NoAlias f s (fun t => t∈entries ts) ws

def Global (ts : List (List (Event (Pattern n) E))) (f : Pattern n → Word → R) (ws : List Word) :=
  ∀ s∈Numbering.hits ts, Identifies f s ws

def Complete (ts : List (List (Event (Pattern n) E))) (f : Pattern n → Word → R) :=
  ∀ ws, LegalList n ws → (Fits ts f ws ↔ Global ts f ws)

def RawSupport (ts : List (List (Event (Pattern n) E))) :=
  ∀ s∈Numbering.hits ts, ∀ t, Required s t → t∈entries ts

def JointSupport (ts : List (List (Event (Pattern n) E))) :=
  (∀ s∈Numbering.hits ts, ∀ t, Required s t → Above s t → t∈entries ts) ∧
  (∀ s∈Numbering.hits ts, ∀ i, ∃ x∈Numbering.hits ts, toggled x i∈entries ts)

theorem faithful : Recode.Faithful (corpus ts) id (replies f ws) ↔ Fits ts f ws := by
  constructor
  · intro r x h y a e
    exact r.2 _ (Numbering.hit.mp h) _ (Numbering.got.mp a) (List.map_inj_left.mpr e).symm
  intro r
  refine ⟨fun _ _ _ _ e => congrArg (replies f ws) e,?_⟩
  intro x h y a e
  exact r x (Numbering.hit.mpr h) y (Numbering.got.mpr a) (List.map_inj_left.mp e.symm)

theorem back (h : Global ts f ws) : Fits ts f ws :=
  fun x a y _ e => h x a y e

theorem acquire (a : Complete ts f) (p : s∈Numbering.hits ts)
    (z : Sole f s t) (d : t≠s) : t∈entries ts := by
  obtain ⟨l,o,h⟩ := z
  apply Classical.byContradiction
  intro b
  have m : Fits ts f l := by
    intro x r y q k
    rcases (h _ _).mp k with e|⟨_,e⟩|⟨e,_⟩
    · exact e.symm
    · exact False.elim (b (e ▸ q))
    exact False.elim (b (e ▸ Numbering.included r))
  exact d (((a l o).mp m) s p t ((h s t).mpr (.inr (.inl ⟨rfl,rfl⟩))))

theorem rawLaw : Complete ts HistoryBranchRaw.raw ↔ RawSupport ts := by
  constructor
  · intro a s p t z
    have d := HistoryBranchLocal.ne z
    exact acquire a p ((HistoryBranchEdge.rawLaw (Ne.symm d)).mpr z) d
  intro a l o
  exact ⟨fun m s p => sufficient (rawConvex _) (a s p) l o (m s p),back⟩

#print axioms faithful
#print axioms back
#print axioms acquire
#print axioms rawLaw
end HistoryBranchCorpus
end Envelope
