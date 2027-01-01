import BranchRawSite
namespace Envelope
namespace HistoryBranchRaw
open HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

def cost (s : Pattern n) (w : Word) := (w.map (charge s)).sum
def base (n : Nat) (w : Word) := (w.map (hub n)).sum

def Minimum (s : Pattern n) (w : Word) (c k : Nat) :=
  Envelope.Sum (graphOf s) w c k ∧ ∀ j, Envelope.Sum (graphOf s) w c j → k≤j

theorem fold (f : Nat → Nat) (a : ∀ x∈w, Least s x c (f x)) :
    Minimum s w c (w.map f).sum := by
  induction w with
  | nil => exact ⟨rfl,fun _ _ => Nat.zero_le _⟩
  | cons x l ih =>
    have p := a x (by simp)
    have q := ih fun y m => a y (List.mem_cons_of_mem _ m)
    simp only [List.map_cons,List.sum_cons]
    refine ⟨⟨_,_,p.1,q.1,rfl⟩,?_⟩
    rintro _ ⟨i,j,u,v,rfl⟩
    exact Nat.add_le_add (p.2 _ u) (q.2 _ v)

theorem rootCost (s : Pattern n) (o : Over (HistoryBranchClass.allowed n) w) :
    Minimum s w 1 (cost s w) := fold _ fun x p => (site s (o x p)).1

theorem hubCost (s : Pattern n) (o : Over (HistoryBranchClass.allowed n) w) (b : 1∉w) :
    Minimum s w 0 (base n w) :=
  fold _ fun x p => (site s (o x p)).2 (fun e => b (e ▸ p))

def Below (s t : Pattern n) := ∀ i, s i=true → t i=true

theorem compareSite (a : Below s t) (x : Nat) : charge s x ≤ charge t x := by
  unfold charge
  split
  · exact Nat.le_refl _
  split
  · exact Nat.le_refl _
  split
  · next h =>
    let i : Fin n := ⟨x-2,by omega⟩
    change price (complement s) i ≤ price (complement t) i
    cases b : s i
    · simp [price,complement,b];split <;> decide
    simp [price,complement,b,a i b]
  exact Nat.le_refl _

theorem compareCost (a : Below s t) (w : Word) : cost s w ≤ cost t w := by
  induction w with
  | nil => exact Nat.le_refl _
  | cons x l ih => exact Nat.add_le_add (compareSite a x) ih

#print axioms fold
#print axioms rootCost
#print axioms hubCost
#print axioms compareSite
#print axioms compareCost
end HistoryBranchRaw
end Envelope
