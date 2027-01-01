import LeafRoute
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

namespace Adaptive
namespace LeafCount
open Sharp SupportGap Triples.Rewards
variable {us : List Nat} {p q : Plan} {n k d : Nat} {g : Energy}

open scoped Classical

def card (D : SetList) := D.eraseDups.length

theorem cardMono (m : D⊆us) : card D≤card us :=
  (distinct D).length_le_of_subset (fun _ h => List.mem_eraseDups.mpr
    (m (List.mem_eraseDups.mp h)))

theorem cardEq (m : D.Nodup) : card D=D.length := by
  exact Nat.le_antisymm ((distinct D).length_le_of_subset
    fun _ h => List.mem_eraseDups.mp h) (m.length_le_of_subset fun _ h =>
    List.mem_eraseDups.mpr h)

def rank (p : Plan) (D : SetList) (x : Bits) := card (route x p ++ D)

theorem rankFork {l r : Plan} (x : Bits) :
    rank (.ask i l r) D x=rank (if x i then r else l) (i::D) x := by
  unfold rank
  rw [route,List.cons_append]
  apply Nat.le_antisymm <;> apply cardMono <;> intro j m <;>
    split at * <;> simp_all only [List.mem_cons,List.mem_append] <;> grind

noncomputable def tax (p : Plan) (D : SetList) (v x : Bits) : Nat :=
  if Pinned D v x then 2^rank p D x else 0

theorem taxLeaf (xs : List Bits) (D : SetList) (v : Bits) :
    (xs.map (tax .leaf D v)).sum=2^card D * mass xs (Pinned D v) := by
  induction xs with
  | nil => simp [mass]
  | cons x xs ih =>
    rw [List.map_cons,List.sum_cons,ih]
    by_cases h : Pinned D v x <;> simp [tax,h,rank,route,mass,Nat.mul_add,Nat.add_comm]

#print axioms taxLeaf
end LeafCount
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
