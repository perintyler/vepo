import PoolMinimum
namespace Envelope
namespace HistoryBranchPool
open HistoryBranchPair HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat} {s t g : Pattern n} {groups : List (Pattern n)} {i : Fin n}

def positive (s : Pattern n) := (List.finRange n).filter s

theorem cardinal (s : Pattern n) :
    (codes s).length=(positive s).length + if (List.finRange n).all s then 0 else 1 := by
  let ps := (positive s).map some
  have e (j : Fin n) : some j∈codes s ↔ s j=true := by
    rw [codes,Numbering.image]
    constructor
    · rintro ⟨i,_,z⟩
      cases a : s i <;> simp [category,a] at z
      exact z ▸ a
    exact fun h => ⟨j,List.mem_finRange _,by simp [category,h]⟩
  have p (j : Fin n) : some j∈ps ↔ s j=true := by simp [ps,positive]
  have a : ps.Nodup := by
    have d : (positive s).Nodup := (List.nodup_finRange n).filter _
    unfold ps
    generalize positive s = u at d ⊢
    induction u with
    | nil => exact .nil
    | cons x l ih =>
      rw [List.nodup_cons] at d
      rw [List.map_cons,List.nodup_cons]
      exact ⟨by simpa using d.1,ih d.2⟩
  have z : none∈codes s ↔ (List.finRange n).all s=false := by
    simp [codes,Numbering.image,category,List.all_eq_false]
  have u : (codes s).Nodup := Holding.unique _
  have l : ps.length=(positive s).length := List.length_map _
  split
  · next h =>
    have r (k) : k∈codes s ↔ k∈ps := by
      cases k with
      | none => simp [z,h,ps]
      | some j => exact (e j).trans (p j).symm
    rw [Nat.add_zero,← l]
    exact Nat.le_antisymm (u.length_le_of_subset fun i => (r i).mp)
      (a.length_le_of_subset fun i => (r i).mpr)
  next h =>
    have b : (none::ps).Nodup := List.nodup_cons.mpr ⟨by simp [ps],a⟩
    have r (k) : k∈codes s ↔ k∈none::ps := by
      cases k with
      | none => simp [z,Bool.eq_false_iff.mpr h]
      | some j => simp [p,e]
    rw [← l,← List.length_cons (a:=none)]
    exact Nat.le_antisymm (u.length_le_of_subset fun i => (r i).mp)
      (b.length_le_of_subset fun i => (r i).mpr)

#print axioms cardinal
end HistoryBranchPool
end Envelope
