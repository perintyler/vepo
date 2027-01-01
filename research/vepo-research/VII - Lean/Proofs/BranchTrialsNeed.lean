import BranchTrials
namespace Envelope
namespace HistoryBranchTrials
open HistoryBranchHidden HistoryBranchBias HistoryBranches HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}
variable {U : Extension} {d : Nat}
variable {us : List Extension} {m : Nat}

def Permit (n d k : Nat) (U : Extension) :=
  Legal (visible n) U ∧ (∀ x, visible n x → ¬U.fresh x) ∧ Arms.Size U d ∧ Prune.Narrow U k

def Feasible (n m d k : Nat) :=
  ∃ us, us.length≤m ∧ (∀ U∈us, Permit n d k U) ∧ Identifies n us

theorem need (h : Feasible n m d k) (p : 0<n) :
    1≤m ∧ 1≤d ∧ 2≤k ∧ (2≤d ∨ (2≤m ∧ 2≤n)) := by
  obtain ⟨us,l,g,r⟩ := h
  have f : ∃ U∈us, ¬Agrees U (fun _ : Fin n => false) (fun _ => true) := by
    apply Classical.byContradiction
    intro a
    have z := r (fun _ => false) (fun _ => true) (fun V v => Classical.byContradiction
      (fun b => a ⟨V,v,b⟩))
    exact Bool.false_ne_true (congrFun z ⟨0,p⟩)
  obtain ⟨V,v,b⟩ := f
  have z := g V v
  have e (s : Fin n → Bool) : Separate (visible n) (graph s).row V :=
    ⟨z.2.1,fun _ _ _ a => ⟨a.1,z.2.1 _ (Nat.le_of_lt_succ ((graph s).bound.2 _ _ _ a).2)⟩⟩
  have a : ¬(d=0 ∨ k≤1) := fun w => b (fun _ o =>
    (HistoryBranchLimit.limited w V z.1 (e _) (e _) z.2.2.1 z.2.2.2 _ o).2.2)
  have j := List.length_pos_of_mem v
  refine ⟨by omega,by omega,by omega,?_⟩
  by_cases u : 2≤d
  · exact .inl u
  have y : ∀ U∈us, Solo n U := by
    intro U i
    obtain ⟨h,s,⟨w,c,b⟩,_⟩ := g U i
    exact ⟨h,s,w,by omega,b⟩
  have q : Fin n := ⟨0,p⟩
  refine .inr ⟨?_,others q ((allBits y).mp r q)⟩
  obtain ⟨s,t,o,i⟩ := fails (y V v) p
  match us with
  | [] => simp at v
  | [_] =>
    simp at v
    subst V
    exact False.elim (o (r s t (by simpa using i)))
  | _::_::_ => simp at l;omega

#print axioms need
end HistoryBranchTrials
end Envelope
