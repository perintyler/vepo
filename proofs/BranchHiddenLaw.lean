import BranchMask
namespace Envelope
namespace HistoryBranchHidden
open HistoryBranchBias HistoryBranches HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}
variable {U : Extension} {d : Nat}

def Complete (n : Nat) (U : Extension) :=
  ∀ s t : Fin n → Bool, Agrees U s t → s=t

def CanRead (n d k : Nat) :=
  ∃ U, Legal (visible n) U ∧ (∀ x, visible n x → ¬U.fresh x) ∧
    Arms.Size U d ∧ Prune.Narrow U k ∧ Complete n U

theorem enough (n : Nat) : Complete n (HistoryBranchPair.attach n) := by
  intro s t h
  apply (HistoryBranches.law s t).mp
  apply (HistoryBranchPair.law s t).mp
  intro q
  exact h _ (HistoryBranchPair.allowedPair q) 1

theorem law (n d k : Nat) : CanRead n d k ↔ n=0 ∨ (2≤d ∧ 2≤k) := by
  constructor
  · rintro ⟨V,l,s,r,b,c⟩
    by_cases a : n=0
    · exact .inl a
    have n1 : 0<n := by omega
    right
    constructor
    · apply Nat.le_of_not_gt
      intro m
      obtain ⟨p,w,q⟩ := r
      obtain ⟨i,j,e,z⟩ := fails ⟨l,s,p,by omega,q⟩ n1
      exact e (c i j z)
    apply Nat.le_of_not_gt
    intro m
    have g (t : Fin n → Bool) : Separate (visible n) (graph t).row V :=
      ⟨s,fun _ _ _ h => ⟨h.1,s _ (Nat.le_of_lt_succ ((graph t).bound.2 _ _ _ h).2)⟩⟩
    have e := c (fun _ => false) (fun _ => true) (fun _ o =>
      (HistoryBranchLimit.family (g _) (g _)
        (fun y h => Nat.le_trans (b y h) (by omega)) o).2.2)
    exact Bool.false_ne_true (congrFun e ⟨0,n1⟩)
  rintro (rfl|⟨p,q⟩)
  · exact ⟨Prune.empty,⟨⟨0,fun _ h => h.elim⟩,⟨id,fun _ h => h.elim⟩⟩,
      fun _ _ h => h,⟨[],Nat.zero_le _,fun _ h => h.elim⟩,
      fun _ h => h.elim,fun _ _ _ => funext fun i => Fin.elim0 i⟩
  obtain ⟨a,b,⟨l,r,w⟩,m⟩ := HistoryBranchPair.valid (n:=n) (fun _ => false)
  exact ⟨_,a,b.1,⟨l,Nat.le_trans r p,w⟩,fun x h => Nat.le_trans (m x h) q,enough n⟩

#print axioms enough
#print axioms law
end HistoryBranchHidden
end Envelope
