import BranchPairCosts
namespace Envelope
namespace HistoryBranchPair
open HistoryBranches HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}

theorem allowedPair (q : Fin n) :
    Over (fun x => visible n x ∨ (attach n).fresh x) (pairWord q) := by
  intro x p
  rcases List.mem_cons.mp p with rfl|h
  · exact .inl (leaf q)
  exact .inr (.inr (List.mem_singleton.mp h))

theorem lower (q : Fin n) (z : Envelope.Sum (row2 s) (pairWord q) c k) :
    (c=0 ∧ 3≤k) ∨ (c=1 ∧ price s q+1≤k) := by
  obtain ⟨i,j,p,r,rfl⟩ := HistoryPairCost.split z
  have u := fromOld (leaf q) p
  have v : visible n c := Nat.le_of_lt_succ ((graph s).bound.2 _ _ _ u).2
  rcases ends r v with ⟨rfl,e⟩|⟨rfl,e⟩
  · have a : i≠0 := fun h => Nat.succ_ne_zero _ ((graph s).diagonal.zero _ _ (h ▸ u))
    omega
  have a := (score s q).2 _ _ (pairSum (j:=0) u ⟨by unfold visible;omega,.self _⟩)
  unfold Before at a
  omega

theorem best (s : Fin n → Bool) (q : Fin n) :
    Best (row2 s) (pairWord q) (if s q then 1 else 0) (if s q then 2 else 3) := by
  have h : row2 s (q.val+2) 0 1 :=
    .old ⟨leaf q,.step ⟨leaf q,.inr ⟨by omega,.inl rfl⟩⟩ (.self _)⟩
  cases e : s q
  · refine ⟨pairSum h (toHub s),fun d m z => ?_⟩
    have a := lower q z
    simp [price,e] at a
    simp [Before]
    omega
  have v : row2 s (q.val+2) 1 1 :=
    .old ⟨leaf q,.step ⟨leaf q,.inr ⟨by omega,.inr ⟨rfl,q,rfl,e⟩⟩⟩ (.self _)⟩
  refine ⟨pairSum v (toRoot s),fun d m z => ?_⟩
  have a := lower q z
  simp [price,e] at a
  simp [Before]
  omega

def reports (s : Fin n → Bool) (q : Fin n) :=
  Picks (row2 s) (maxima (row2 s) (pairWord q)) 1

theorem read (s : Fin n → Bool) (q : Fin n) : reports s q ↔ s q=true := by
  rw [reports,reduced]
  have b := best s q
  constructor
  · rintro ⟨_,_,e⟩
    have f := (Envelope.unique b e).1
    split at f
    · assumption
    contradiction
  intro e
  rw [ite_eq_left e] at b
  exact ⟨by simp [pairWord],_,b⟩

theorem law (s t : Fin n → Bool) :
    (∀ q, reports s q ↔ reports t q) ↔
    Substitutable (visible n) (graph s).row (graph t).row := by
  rw [HistoryBranches.law,funext_iff]
  simp [read]

#print axioms allowedPair
#print axioms lower
#print axioms best
#print axioms read
#print axioms law
end HistoryBranchPair
end Envelope
