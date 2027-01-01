import BranchRawSum
namespace Envelope
namespace HistoryBranchRaw
open HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

def Active (n : Nat) (w : Word) :=
  n+3∈w ∧ 1∉w ∧ ∃ q : Fin n, q.val+2∈w

def raw (s : Pattern n) (w : Word) := Picks (graphOf s) w

theorem options (a : Active n w) (p : Envelope.Sum (graphOf s) w c k) :
    c=0 ∨ c=1 := by
  obtain ⟨q,e⟩ := a.2.2
  obtain ⟨_,d⟩ := Arms.reachable p e
  obtain ⟨_,v⟩ := Arms.reachable p a.1
  have b := ((graph (complement s)).bound.2 _ _ _ (HistoryBranchPair.fromOld (leaf q) d)).2
  have := ends v (Nat.le_of_lt_succ b)
  omega

theorem size (a : Active n w) : 2≤w.length := by
  obtain ⟨q,e⟩ := a.2.2
  have p := a.1
  match w with
  | [] => cases p
  | [_] => simp at p e;omega
  | _::_::_ => simp

theorem race (s : Pattern n) (o : Over (HistoryBranchClass.allowed n) w) (a : Active n w) :
    raw s w (if cost s w < base n w then 1 else 0) := by
  have r := rootCost s o
  have h := hubCost s o a.2.1
  split
  · refine ⟨size a,_,r.1,fun c k m => ?_⟩
    unfold Before
    rcases options a m with rfl|rfl
    · have := h.2 _ m;omega
    have := r.2 _ m;omega
  refine ⟨size a,_,h.1,fun c k m => ?_⟩
  unfold Before
  rcases options a m with rfl|rfl
  · have := h.2 _ m;omega
  have := r.2 _ m;omega

theorem duel (s t : Pattern n) (o : Over (HistoryBranchClass.allowed n) w) (a : Active n w) :
    raw s w=raw t w ↔ (cost s w < base n w ↔ cost t w < base n w) := by
  have p := race s o a
  have q := race t o a
  constructor
  · intro h
    rw [h] at p
    have := Prune.uniquePick p q
    split at this <;> split at this <;> omega
  intro e
  simp only [e] at p
  funext c
  apply propext
  exact ⟨fun j => (Prune.uniquePick p j) ▸ q,fun j => (Prune.uniquePick q j) ▸ p⟩

#print axioms options
#print axioms size
#print axioms race
#print axioms duel
end HistoryBranchRaw
end Envelope
