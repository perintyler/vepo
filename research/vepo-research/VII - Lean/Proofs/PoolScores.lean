import PoolWord
namespace Envelope
namespace HistoryBranchWord
open HistoryBranches HistoryBranchPool HistoryBranchPair HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat} {s t g : Pattern n} {groups : List (Pattern n)} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat}

def total (s : Pattern n) : List (Fin n) → Nat
  | [] => 1
  | i::l => price s i + total s l

theorem realize (s : Pattern n) (qs : List (Fin n)) :
    Envelope.Sum (row2 s) (sites qs) 0 (qs.length+2) ∧
    Envelope.Sum (row2 s) (sites qs) 1 (total s qs) := by
  induction qs with
  | nil => exact ⟨⟨2,0,toHub s,rfl,rfl⟩,⟨1,0,toRoot s,rfl,rfl⟩⟩
  | cons q l ih =>
    obtain ⟨i,j,p,r,h⟩ := HistoryPairCost.split (score s q).1
    have := dag r.2
    exact ⟨⟨1,_,.old ⟨leaf q,.step ⟨leaf q,.inr ⟨by omega,.inl rfl⟩⟩ (.self _)⟩,
      ih.1,by simp;omega⟩,⟨i,_,.old p,ih.2,by rw [total];omega⟩⟩

theorem limit (p : visible n c) (h : Envelope.Sum (row2 s) (sites qs) c k) :
    (c=0 ∧ qs.length+2≤k) ∨ (c=1 ∧ total s qs≤k) := by
  induction qs generalizing k with
  | nil =>
    obtain ⟨i,j,v,b,rfl⟩ := h
    change j=0 at b
    have := ends v p
    simp [total]
    omega
  | cons q l ih =>
    obtain ⟨i,j,v,b,rfl⟩ := h
    have z := HistoryBranchPair.fromOld (leaf q) v
    rcases ih b with ⟨rfl,e⟩|⟨rfl,e⟩
    · have a : i≠0 := fun h => Nat.succ_ne_zero _ ((graph s).diagonal.zero _ _ (h ▸ z))
      simp
      omega
    have a := (score s q).2 _ _ (pairSum (j:=0) z ⟨by unfold visible;omega,.self _⟩)
    unfold Before at a
    simp [total]
    omega

theorem tight (s : Pattern n) (qs : List (Fin n)) :
    qs.length+1≤total s qs ∧ (total s qs=qs.length+1 ↔ ∀ q∈qs, s q=true) := by
  induction qs with
  | nil => simp [total]
  | cons q l ih =>
    cases a : s q <;> simp [total,price,a,← ih.2] <;> omega

#print axioms realize
#print axioms limit
#print axioms tight
end HistoryBranchWord
end Envelope
