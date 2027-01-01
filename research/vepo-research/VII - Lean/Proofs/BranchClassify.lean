import BranchForm
namespace Envelope
namespace HistoryBranchClass
open HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat} {s t g : Pattern n} {groups : List (Pattern n)} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat}
variable {w : Word}

theorem readID (s g : Pattern n) (h : positive g≠[]) :
    Picks (row2 (complement s)) (sites (positive g)) (if clean s g then 1 else 0) := by
  have v := wordTest s g
  rw [accepted,or_iff_right h,HistoryBranchWord.unchanged _
    (show (positive g).Nodup from (List.nodup_finRange _).filter _)] at v
  split
  · next b => exact v.mpr b
  next b =>
    have r := (realize (complement s) (positive g)).1
    obtain ⟨c,k,t⟩ := attain r
    have l : 2≤(sites (positive g)).length := by
      generalize positive g = z at *
      cases z with
      | nil => contradiction
      | cons q qs => cases qs <;> simp [sites]
    have d : visible n c := by
      have a := t.1
      generalize positive g = z at *
      cases z with
      | nil => contradiction
      | cons q qs =>
        obtain ⟨_,_,p,_⟩ := a
        exact Nat.le_of_lt_succ ((graph (complement s)).bound.2 _ _ _ (HistoryBranchPair.fromOld (leaf q) p)).2
    rcases HistoryBranchWord.limit d t.1 with ⟨rfl,_⟩|⟨rfl,_⟩
    · exact ⟨l,k,t⟩
    exact False.elim (b (v.mp ⟨l,k,t⟩))

theorem law (s t : Pattern n) (o : Over (allowed n) w) :
    outcome (complement s) w=outcome (complement t) w ↔
      clean s (extract n w)=clean t (extract n w) := by
  by_cases p : n+3∈w
  · rw [response _ p o,response _ p o]
    by_cases e : positive (extract n w)=[]
    · rw [e]
      have z (u : Pattern n) : clean u (extract n w)=true := (wordTest _ _).mp (.inl e)
      simp [funext_iff,Picks,sites,z]
    have a := readID s _ e
    have b := readID t _ e
    constructor
    · intro h
      rw [h] at a
      have := Prune.uniquePick a b
      split at this <;> split at this <;> simp_all
    intro h
    rw [h] at a
    funext c
    apply propext
    exact ⟨fun j => (Prune.uniquePick a j) ▸ b,fun j => (Prune.uniquePick b j) ▸ a⟩
  have z (u : Pattern n) : clean u (extract n w)=true := by simp [zeros,extract,p]
  rw [quiet _ (complement t) o p,z,z]
  simp

#print axioms readID
#print axioms law
end HistoryBranchClass
end Envelope
