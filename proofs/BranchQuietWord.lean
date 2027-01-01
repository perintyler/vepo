import BranchQuiet
namespace Envelope
namespace HistoryBranchClass
open HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat} {s t g : Pattern n} {groups : List (Pattern n)} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat}
variable {w : Word}

def outcome (s : Pattern n) (w : Word) :=
  Picks (row2 s) (maxima (row2 s) w)

theorem unchanged (s t : Pattern n) (h : Over (allowed n) w) :
    maxima (row2 s) w=maxima (row2 t) w :=
  HistoryBranchLimit.reductions (fun i j _ _ => reaches s t i j)
    (HistoryBranchPair.valid s).2.1 (HistoryBranchPair.valid t).2.1 h

theorem costs (s : Pattern n) (b : n+3∉w) :
    Envelope.Sum (row2 s) w c k ↔ Envelope.Sum (Path (short n) (graph s).row) w c k := by
  induction w generalizing k with
  | nil => rfl
  | cons i l ih =>
    simp only [List.mem_cons,not_or] at b
    simp only [Envelope.Sum,removeTip s (Ne.symm b.1),ih b.2]

theorem restricted (s : Pattern n) (b : n+3∉w) :
    Picks (row2 s) w c ↔ Picks (Path (short n) (graph s).row) w c := by
  simp only [Picks,Best,costs s b]

theorem quiet (s t : Pattern n) (h : Over (allowed n) w) (b : n+3∉w) :
    outcome s w=outcome t w := by
  unfold outcome
  rw [← unchanged s t h]
  have a : ∀ x∈maxima (row2 s) w, x∈w :=
    fun _ p => List.mem_eraseDups.mp (List.mem_filter.mp p).1
  have z : n+3∉maxima (row2 s) w := fun p => b (a _ p)
  have o : Over (fun x => visible n x ∨ (short n).fresh x) (maxima (row2 s) w) := by
    intro y p
    rcases h y (a y p) with r|r
    · exact .inl r
    exact .inr (r.resolve_right (fun e => z (e ▸ p)))
  funext c
  apply propext
  rw [restricted s z,restricted t z]
  exact (HistoryBranchLimit.family (apart s) (apart t) (fun _ _ => Nat.le_refl _) o).2.1 c

#print axioms unchanged
#print axioms costs
#print axioms restricted
#print axioms quiet
end HistoryBranchClass
end Envelope
