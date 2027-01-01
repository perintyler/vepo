import RareStatistics
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Rare
variable {m i : Nat} {us vs : List Nat}

theorem nonnegative (xs : List Nat) (b x : Nat) : 0≤weight xs b x :=
  Int.pow_nonneg (by have := List.count_le_length (l:=xs) (a:=x);omega)

theorem oneTerm {f : Nat → Int} (w : ∀ x, 0≤f x) (p : i∈us) :
    f i≤add us f := by
  induction us with
  | nil => cases p
  | cons x xs ih =>
    rw [add]
    rcases List.mem_cons.mp p with rfl|m
    · exact Int.le_add_of_nonneg_right (positive _ w)
    have := w x
    have := ih m
    omega

theorem lone (m b : Nat) :
    ((2*m+10:Nat):Int)-1 ≥ 0 ∧
    (((2*m+10:Nat):Int)-1)^b≤gain (twins m++right) b := by
  have l : 0∈right := by decide
  have h := oneTerm (nonnegative (twins m++right) b) (List.mem_append_right (twins m) l)
  refine ⟨by omega,?_⟩
  rw [weight] at h
  rw [(separate (separateRight m)).2 _ l,List.length_append,size,
    show right.length=10 from rfl,show right.count 0=1 from rfl] at h
  exact h

theorem crowded (m b : Nat) :
    gain (twins m++left) b≤((2*m+10:Nat):Int)*(((2*m+10:Nat):Int)-2)^b := by
  have a (x) (v : x∈twins m++left) : 2≤(twins m++left).count x := by
    rcases List.mem_append.mp v with t|t
    · rw [(separate (separateLeft m)).1 x t,pair t];decide
    rw [(separate (separateLeft m)).2 x t]
    simp [left] at t
    rcases t with rfl|rfl|rfl|rfl <;> decide
  have e : (twins m++left).length=2*m+10 := by rw [List.length_append,size];rfl
  rw [← e,← constant]
  apply weaker
  intro x v
  have := List.count_le_length (l:=twins m++left) (a:=x)
  have := a x v
  exact power (by omega) (by omega) b

#print axioms lone
#print axioms crowded
end Rare
end Marginal
end Occupancy
