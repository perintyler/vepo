import RareTwins
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Rare
variable {m i : Nat} {us vs : List Nat}

def collision (us : List Nat) := add us (fun x => us.count x)

theorem separate (d : ∀ x∈us, x∉vs) :
    (∀ x∈us, (us++vs).count x=us.count x) ∧
    (∀ x∈vs, (us++vs).count x=vs.count x) := by
  constructor
  · intro x m
    simp [List.count_append,List.count_eq_zero_of_not_mem (d x m)]
  intro x n
  have u : x∉us := fun m => d x m n
  simp [List.count_append,List.count_eq_zero_of_not_mem u]

theorem collide (d : ∀ x∈us, x∉vs) :
    collision (us++vs)=collision us+collision vs := by
  unfold collision
  rw [appendSum]
  congr 1
  · exact addExt (fun x m => by rw [(separate d).1 x m])
  exact addExt (fun x m => by rw [(separate d).2 x m])

theorem boundedBy (d : ∀ x∈twins m, x∉vs) (h : Bounded vs 4) :
    Bounded (twins m++vs) 4 ∧ ∀ x∈twins m, (twins m++vs).count x=2 := by
  have a (x) (l : x∈twins m) := ((separate d).1 x l).trans (pair l)
  refine ⟨?_,a⟩
  intro x w
  rcases List.mem_append.mp w with p|p
  · rw [a x p];decide
  rw [(separate d).2 x p];exact h x p

theorem bounds : Bounded left 4 ∧ Bounded right 4 := by
  constructor <;> intro x m <;> simp [left,right] at m <;>
    rcases m with rfl|rfl|rfl|rfl <;> decide

theorem identity (m : Nat) :
    collision (twins m++left)=collision (twins m++right) ∧
    (Cache.pack id (twins m++left)).Perm (Cache.pack id (twins m++right)) := by
  constructor
  · rw [collide (separateLeft m),collide (separateRight m),
      show collision left=collision right by decide]
  apply (List.perm_ext_iff_of_nodup (nodup _) (nodup _)).mpr
  intro x
  simp [member,left,right]

#print axioms identity
end Rare
end Marginal
end Occupancy
