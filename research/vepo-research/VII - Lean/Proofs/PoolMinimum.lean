import PoolTarget
namespace Envelope
namespace HistoryBranchPool
open HistoryBranchPair HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat} {s t g : Pattern n} {groups : List (Pattern n)} {i : Fin n}

def category (s : Pattern n) (i : Fin n) := if s i then some i else none

def codes (s : Pattern n) := Numbering.used (List.finRange n) (category s)

def tag (s g : Pattern n) :=
  (List.finRange n).find? (fun i => s i && g i)

theorem marks (p : Isolates s g i) : tag s g=category s i := by
  unfold tag
  cases h : (List.finRange n).find? (fun i => s i && g i) with
  | none =>
    have e := List.find?_eq_none.mp h i (List.mem_finRange _)
    simp [p.1] at e
    simp [category,e]
  | some j =>
    have e := List.find?_some h
    obtain ⟨a,b⟩ := Bool.and_eq_true_iff.mp e
    have d := p.2 j b a
    subst j
    simp [category,a]

theorem lower (a : Recognizes groups s) : (codes s).length≤groups.length := by
  have b : codes s ⊆ groups.map (tag s) := by
    intro c m
    obtain ⟨j,_,rfl⟩ := Numbering.image.mp m
    obtain ⟨u,p,q⟩ := criterion.mp a j
    exact List.mem_map.mpr ⟨u,p,marks q⟩
  have z := List.Nodup.length_le_of_subset (show (codes s).Nodup from Holding.unique _) b
  simpa using z

def menu (s : Pattern n) := (codes s).map fun c i => category s i == c

theorem upper (s : Pattern n) : Recognizes (menu s) s := by
  apply criterion.mpr
  intro i
  have b : category s i ∈ codes s := Numbering.image.mpr ⟨i,List.mem_finRange _,rfl⟩
  refine ⟨fun j => category s j == category s i,List.mem_map.mpr ⟨_,b,rfl⟩,by simp,?_⟩
  intro j p v
  have z : category s j=category s i := eq_of_beq p
  cases h : s i <;> simp [category,h,v] at z
  exact z

theorem minimum (s : Pattern n) (m : Nat) :
    (∃ gs, Recognizes gs s ∧ gs.length≤m) ↔ (codes s).length≤m := by
  refine ⟨fun ⟨_,a,b⟩ => Nat.le_trans (lower a) b,fun e => ⟨_,upper s,?_⟩⟩
  simpa [menu] using e

#print axioms marks
#print axioms lower
#print axioms upper
#print axioms minimum
end HistoryBranchPool
end Envelope
