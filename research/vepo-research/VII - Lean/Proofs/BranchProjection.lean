import BranchAugmentLaw
namespace Envelope
namespace HistoryBranchHierarchy
open HistoryBranchAugment HistoryBranchCorpus HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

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

open HistoryBranchAdaptive HistoryBranchSupport
variable {gs : List (Pattern n)}

def words (gs : List (Pattern n)) := gs.map fun g => sites (positive g)

theorem lift (g : Pattern n) : extract n (sites (positive g))=g := by
  funext i
  apply Bool.eq_iff_iff.mpr
  simp [extract,HistoryBranchWord.mem,positive]
  grind

theorem wordList (gs : List (Pattern n)) :
    LegalList n (words gs) ∧ (words gs).map (extract n)=gs := by
  constructor
  · intro w m
    obtain ⟨g,_,rfl⟩ := List.mem_map.mp m
    exact visibleSites _
  induction gs with
  | nil => rfl
  | cons x l ih => simp only [words,List.map_cons,lift] at *;rw [ih]

theorem equal (o : LegalList n ws) :
    EqualOn answers s t ws ↔ profile (ws.map (extract n)) s=profile (ws.map (extract n)) t := by
  rw [profile,profile,List.map_inj_left]
  constructor
  · intro h g p
    obtain ⟨w,m,rfl⟩ := List.mem_map.mp p
    exact (HistoryBranchClass.law _ _ (o w m)).mp (h _ m)
  intro h w m
  exact (HistoryBranchClass.law _ _ (o w m)).mpr (h _ (List.mem_map_of_mem m))

theorem good (o : LegalList n ws) :
    HistoryBranchCorpus.Fits ts answers ws ↔
      Recode.Faithful (corpus ts) id (profile (ws.map (extract n))) := by
  constructor
  · intro h
    refine ⟨fun _ _ _ _ e => congrArg _ e,?_⟩
    intro x p y a b
    exact h _ (Numbering.hit.mpr p) _ (Numbering.got.mpr a) ((equal o).mpr b.symm)
  intro h x p y a b
  exact h.2 x (Numbering.hit.mp p) _ (Numbering.got.mp a) ((equal o).mp b).symm

theorem allGood (o : LegalList n ws) :
    Global ts answers ws ↔ EnoughFor ts (ws.map (extract n)) := by
  constructor
  · intro h x p
    exact criterion.mp fun y a => h _ p _ ((equal o).mpr a.symm)
  intro h x p y a
  exact criterion.mpr (h x p) _ ((equal o).mp a).symm

#print axioms lift
#print axioms wordList
#print axioms equal
#print axioms good
#print axioms allGood
end HistoryBranchHierarchy
end Envelope
