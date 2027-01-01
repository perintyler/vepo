import RatioZero
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Transition
open Mean.Ratio
variable {m d j i : Nat} {us vs : List Nat}

def emit : Nat → List Nat → List Nat
  | _,[] => []
  | i,x::xs => List.replicate x i ++ emit (i+1) xs

theorem length (i : Nat) (us : List Nat) : (emit i us).length=us.sum := by
  induction us generalizing i with
  | nil => rfl
  | cons x xs ih => rw [emit,List.length_append,List.length_replicate,ih,List.sum_cons]

theorem between (n : j∈emit i us) : i≤j ∧ j<i+us.length := by
  induction us generalizing i with
  | nil => cases n
  | cons x xs ih =>
    rw [emit,List.mem_append,List.mem_replicate] at n
    rw [List.length_cons]
    rcases n with h|h
    · omega
    have := ih h
    omega

def valid (us : List Nat) := ∀ x∈us, 1≤x ∧ x≤4

theorem present (h : valid us) (l : i≤j) (u : j<i+us.length) : j∈emit i us := by
  induction us generalizing i with
  | nil => simp at u;omega
  | cons x xs ih =>
    rw [emit,List.mem_append,List.mem_replicate]
    rw [List.length_cons] at u
    have := h x List.mem_cons_self
    by_cases e : i=j
    · exact Or.inl (by omega)
    exact Or.inr (ih (fun _ m => h _ (List.mem_cons_of_mem _ m)) (by omega) (by omega))

theorem join (i : Nat) (us vs : List Nat) :
    emit i (us++vs)=emit i us++emit (i+us.length) vs := by
  induction us generalizing i with
  | nil => rfl
  | cons x xs ih =>
    rw [List.cons_append,emit,emit,List.append_assoc,ih,List.length_cons]
    rw [show i+1+xs.length=i+(xs.length+1) by omega]

#print axioms join
#print axioms present
end Transition
end Marginal
end Occupancy
