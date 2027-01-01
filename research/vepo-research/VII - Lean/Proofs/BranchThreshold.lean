import BranchRawFlat
namespace Envelope
namespace HistoryBranchRaw
open HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

def penalty (s : Pattern n) (x : Nat) :=
  if x=0 ∨ x=n+2 then 1 else
    if h : 2≤x ∧ x≤n+1 then (if s ⟨x-2,by omega⟩ then 1 else 0) else 0

def losses (s : Pattern n) (w : Word) := (w.map (penalty s)).sum

theorem balance (s : Pattern n) (b : 1∉w) :
    cost s w + w.count (n+3)=base n w + losses s w := by
  induction w with
  | nil => simp [cost,base,losses]
  | cons x w ih =>
    simp only [List.mem_cons,not_or] at b
    have a : charge s x + (if x=n+3 then 1 else 0)=hub n x + penalty s x := by
      simp only [charge,hub,penalty,price,complement,Bool.not_eq_true']
      grind
    specialize ih b.2
    simp only [cost,base,losses,List.map_cons,List.sum_cons,List.count_cons,beq_iff_eq] at *
    omega

def test (s : Pattern n) (w : Word) := Active n w ∧ losses s w < w.count (n+3)

theorem strict (s : Pattern n) (a : Active n w) :
    test s w ↔ cost s w < base n w := by
  have := balance s a.2.1
  rw [test,and_iff_right a]
  omega

theorem antitone (h : Below s t) (b : test t w) : test s w :=
  (strict s b.1).mpr (Nat.lt_of_le_of_lt (compareCost h w) ((strict t b.1).mp b))

theorem law (s t : Pattern n) (o : Over (HistoryBranchClass.allowed n) w) :
    raw s w=raw t w ↔ (test s w ↔ test t w) := by
  by_cases h : Active n w
  · rw [duel s t o h,strict s h,strict t h]
  simp [flat s t o h,test,h]

#print axioms balance
#print axioms strict
#print axioms antitone
#print axioms law
end HistoryBranchRaw
end Envelope
