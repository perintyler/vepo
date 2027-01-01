import BranchActive
namespace Envelope
namespace HistoryBranchClass
open HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat} {s t g : Pattern n} {groups : List (Pattern n)} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat}
variable {w : Word}

theorem shape (s : Pattern n) (p : n+3∈w) (o : Over (allowed n) w) :
    (maxima (row2 s) w).Perm (sites (positive (extract n w))) := by
  classical
  apply (List.perm_ext_iff_of_nodup (Arms.freeMax _ _).1
    (simple ((List.nodup_finRange _).filter _))).mpr
  intro y
  rw [HistoryBranchWord.mem]
  constructor
  · intro h
    have v := List.mem_eraseDups.mp (List.mem_filter.mp h).1
    have a := o y v
    simp only [allowed,visible,attach] at a
    have b : ¬(y=0 ∨ y=1 ∨ y=n+2) := fun e => strand s p y e h
    by_cases z : y=n+3
    · exact .inl z
    let q : Fin n := ⟨y-2,by omega⟩
    have d : y=q.val+2 := by simp [q];omega
    exact .inr ⟨q,by simp [extract,p,← d,v],d⟩
  intro h
  have a : y∈w ∧ (y=n+3 ∨ (2≤y ∧ y≤n+1)) := by
    rcases h with rfl|⟨q,e,rfl⟩
    · exact ⟨p,.inl rfl⟩
    simp [extract,p] at e
    exact ⟨e,.inr ⟨by omega,leaf q⟩⟩
  exact List.mem_filter.mpr ⟨List.mem_eraseDups.mpr a.1,decide_eq_true
    (fun _ _ d r => d (terminal s a.2 r))⟩

theorem response (s : Pattern n) (p : n+3∈w) (o : Over (allowed n) w) :
    outcome s w=Picks (row2 s) (sites (positive (extract n w))) :=
  funext fun _ => propext (HistoryDirect.permPicks (shape s p o))

#print axioms shape
#print axioms response
end HistoryBranchClass
end Envelope
