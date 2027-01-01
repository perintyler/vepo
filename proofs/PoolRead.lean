import PoolScores
namespace Envelope
namespace HistoryBranchWord
open HistoryBranches HistoryBranchPool HistoryBranchPair HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat} {s t g : Pattern n} {groups : List (Pattern n)} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat}

theorem winner (s : Pattern n) (d : qs≠[]) :
    Picks (row2 s) (sites qs) 1 ↔ ∀ q∈qs, s q=true := by
  have r := realize s qs
  have t := tight s qs
  constructor
  · rintro ⟨_,k,h⟩
    have b := h.2 _ _ r.1
    have e := limit (by unfold visible;omega) h.1
    unfold Before at b
    exact t.2.mp (by omega)
  intro e
  have b := t.2.mpr e
  refine ⟨?_,_,r.2,fun c k h => ?_⟩
  · cases qs with
    | nil => contradiction
    | cons i l => cases l <;> simp [sites]
  have v : visible n c := by
    cases qs with
    | nil => contradiction
    | cons i l =>
      obtain ⟨_,_,p,_⟩ := h
      exact Nat.le_of_lt_succ ((graph s).bound.2 _ _ _
        (HistoryBranchPair.fromOld (leaf i) p)).2
  have a := limit v h
  unfold Before
  omega

def complement (s : Pattern n) := fun i => !(s i)

def accepted (s g : Pattern n) :=
  positive g=[] ∨ Picks (row2 (complement s))
    (maxima (row2 (complement s)) (sites (positive g))) 1

theorem wordTest (s g : Pattern n) : accepted s g ↔ clean s g=true := by
  have a : (positive g).Nodup := (List.nodup_finRange n).filter _
  rw [accepted,unchanged _ a,zeros]
  by_cases p : positive g=[]
  · have h (i : Fin n) (b : g i=true) : False := by
      have v : i∈positive g := by simp [positive,b]
      rw [p] at v
      cases v
    exact ⟨fun _ i b => (h i b).elim,fun _ => .inl p⟩
  rw [or_iff_right p,winner _ p]
  simp [positive,complement]

#print axioms winner
#print axioms wordTest
end HistoryBranchWord
end Envelope
