import MarginalReports
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Rare
variable {m i : Nat} {us vs : List Nat}

def left := [0,0,1,1,2,2,3,3,3,3]
def right := [0,1,1,1,2,2,2,3,3,3]

def twins : Nat → List Nat
  | 0 => []
  | n+1 => (n+4)::(n+4)::twins n

theorem size (m : Nat) : (twins m).length=2*m := by
  induction m with
  | zero => rfl
  | succ m ih => simp [twins,ih]; omega

theorem range (a : i∈twins m) : 4≤i ∧ i<m+4 := by
  induction m with
  | zero => cases a
  | succ m ih =>
    simp only [twins,List.mem_cons] at a
    rcases a with e|e|v
    · omega
    · omega
    have := ih v
    omega

theorem pair (a : i∈twins m) : (twins m).count i=2 := by
  induction m with
  | zero => cases a
  | succ m ih =>
    by_cases e : i=m+4
    · subst i
      have z : m+4∉twins m := fun w => by have := range w;omega
      simp [twins,List.count_eq_zero_of_not_mem z]
    have w : i∈twins m := by simpa [twins,e] using a
    simp [twins,ih w,Ne.symm e]

theorem separateLeft (m : Nat) : ∀ x∈twins m, x∉left := by
  intro x w
  have := range w
  simp [left];omega

theorem separateRight (m : Nat) : ∀ x∈twins m, x∉right := by
  intro x w
  have := range w
  simp [right];omega

#print axioms pair
end Rare
end Marginal
end Occupancy
