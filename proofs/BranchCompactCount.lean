import BranchSavingsExact
namespace Envelope
namespace HistoryBranchCompact
open HistoryBranchSize HistoryBranchHierarchy HistoryBranchAugment HistoryBranchCorpus HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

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

open HistoryGroupPanel

def collected (xs : List (Pattern n)) (s : Pattern n) :=
  Numbering.used (xs.filter (swapBit s)) HistoryGroupPanel.pack

theorem gathered {xs : List (Pattern n)} :
    HistoryGroupPanel.pack t∈collected xs s ↔ t∈xs ∧ Swap s t := by
  simp [collected,Numbering.image,packed,swapLaw]

def covered (xs : List (Pattern n)) (s : Pattern n) :=
  let k := (positive s).length
  (collected xs s).length + 2^k + 2^(n-k) == 2^n+1

theorem coverage (xs : List (Pattern n)) (s : Pattern n) :
    covered xs s=true ↔ ∀ t, Swap s t → t∈xs := by
  let a := collected xs s
  let b := (opposites s).map HistoryGroupPanel.pack
  have u : a.Nodup := Holding.unique _
  have v : b.Nodup := mapOnce _ (fun _ _ p => packed.mp p) ((once _).filter _)
  have w : a ⊆ b := by
    intro x m
    obtain ⟨t,p,rfl⟩ := Numbering.image.mp m
    exact List.mem_map.mpr ⟨t,(opp s t).mpr (gathered.mp m).2,rfl⟩
  have size : b.length=(opposites s).length := List.length_map _
  have z := HistoryBranchSize.count s
  simp only [covered,beq_iff_eq]
  change a.length+_+_= _ ↔ _
  constructor
  · intro e t p
    have r : HistoryGroupPanel.pack t∈a := by
      apply Classical.byContradiction
      intro g
      have m : HistoryGroupPanel.pack t :: a ⊆ b := by
        intro x k
        rcases List.mem_cons.mp k with rfl|q
        · exact List.mem_map.mpr ⟨t,(opp s t).mpr p,rfl⟩
        exact w q
      have f := (List.nodup_cons.mpr ⟨g,u⟩).length_le_of_subset m
      rw [List.length_cons] at f
      omega
    exact (gathered.mp r).1
  intro h
  have y : b ⊆ a := by
    intro x m
    obtain ⟨t,p,rfl⟩ := List.mem_map.mp m
    have q := (opp _ _).mp p
    exact gathered.mpr ⟨h _ q,q⟩
  have f := sameSize u v (fun x => ⟨fun m => w m,fun m => y m⟩)
  omega

#print axioms gathered
#print axioms coverage
end HistoryBranchCompact
end Envelope
