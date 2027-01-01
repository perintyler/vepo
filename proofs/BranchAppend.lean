import BranchLaw
namespace Envelope
namespace HistoryBranchOne
open HistoryBranches HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}

def add (n : Nat) : Extension :=
  ⟨fun x => x=n+2,fun _ => [2,1]⟩

abbrev extRow (s : Fin n → Bool) := Path (add n) (graph s).row

theorem safe (h : 0<n) (s : Fin n → Bool) :
    Legal (visible n) (add n) ∧ Separate (visible n) (graph s).row (add n) := by
  refine ⟨⟨⟨n+3,?_⟩,⟨fun _ => 0,?_⟩⟩,?_,?_⟩
  · simp [add]
  · intro x _ y e
    left
    simp [add] at e
    unfold visible
    omega
  · simp [add,visible]
    omega
  intro x y k p
  refine ⟨p.1,?_⟩
  change y≠n+2
  have := (graph s).bound.2 x y k p
  omega

theorem original (p : visible n x) (r : extRow s x c k) : (graph s).row x c k := by
  cases r with
  | old z => exact z
  | self h | step h =>
    change x=n+2 at h
    unfold visible at p
    omega

theorem fromFresh (h : 0<n) (r : extRow s (n+2) c k) (d : c≤1) :
    ∃ x j, (x=2 ∨ x=1) ∧ (graph s).row x c j ∧ k=j+1 := by
  cases r with
  | old p => have z := p.1;unfold visible at z; omega
  | self => omega
  | @step _ y _ i _ p z =>
    have e : y=2 ∨ y=1 := by simpa [add] using p
    exact ⟨_,_,e,original (by unfold visible;omega) z,rfl⟩

#print axioms safe
#print axioms original
#print axioms fromFresh
end HistoryBranchOne
end Envelope
