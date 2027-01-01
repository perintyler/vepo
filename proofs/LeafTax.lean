import LeafRank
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

theorem repeatedRank (m : i∈D) : rank p (i::D) x=rank p D x := by
  apply Nat.le_antisymm <;> apply cardMono <;> intro j h <;>
    simp only [List.mem_append,List.mem_cons] at h ⊢ <;> grind

theorem oldTax (l r : Plan) (m : i∈D) (v : Bits) :
    tax (.ask i l r) D v=tax (if v i then r else l) D v := by
  funext x
  by_cases h : Pinned D v x
  · simp only [tax,h,ite_true,rankFork,h i m,repeatedRank m]
  simp [tax,h]

theorem child {b : Bool} (m : i∉D) :
    Pinned (i::D) (setAt v i b) x ↔ x i=b ∧ Pinned D v x := by
  have e (j) (r : j∈D) : setAt v i b j=v j := by
    simp [setAt,show j≠i by rintro rfl;contradiction]
  simp only [Pinned,List.forall_mem_cons]
  exact ⟨fun h => ⟨by simpa [setAt] using h.1, fun j a => (h.2 _ a).trans (e j a)⟩,
    fun h => ⟨by simpa [setAt] using h.1, fun j a => (h.2 _ a).trans (e j a).symm⟩⟩

theorem newTax (l r : Plan) (m : i∉D) (v x : Bits) :
    tax (.ask i l r) D v x=tax l (i::D) (setAt v i false) x+
      tax r (i::D) (setAt v i true) x := by
  cases h : x i <;> simp [tax,child m,rankFork,h]

theorem taxStep (l r : Plan) (m : i∉D) (v : Bits) (xs : List Bits) :
    (xs.map (tax (.ask i l r) D v)).sum=
      (xs.map (tax l (i::D) (setAt v i false))).sum+
      (xs.map (tax r (i::D) (setAt v i true))).sum := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    simp only [List.map_cons,List.sum_cons,ih,newTax l r m]
    omega

#print axioms taxStep
end LeafCount
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
