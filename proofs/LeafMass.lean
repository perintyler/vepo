import LeafTax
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

theorem count (s : queries p⊆us) (d : D⊆us) (h : D.Nodup) (v : Bits) :
    ((worlds us).map (tax p D v)).sum=2^us.length*reachableLeaves p D v := by
  induction p generalizing D v with
  | leaf =>
    rw [taxLeaf,cardEq h,CutModel.volume v h d,reachableLeaves,Nat.mul_one]
  | ask i l r a b =>
    rw [queries,List.cons_subset,List.append_subset] at s
    rw [reachableLeaves]
    split
    · rename_i m
      rw [oldTax l r m]
      split
      · exact b s.2.2 d h v
      exact a s.2.1 d h v
    rename_i m
    have e := List.cons_subset.mpr ⟨s.1,d⟩
    have u := List.nodup_cons.mpr ⟨m,h⟩
    rw [taxStep l r m,a s.2.1 e u,b s.2.2 e u,Nat.mul_add]

def visits (p : Plan) := reachableLeaves p [] base

theorem countLaw (s : queries p⊆us) :
    ((worlds us).map (fun x => 2^card (route x p))).sum=2^us.length*visits p := by
  have e : tax p [] base=(fun x => 2^card (route x p)) := by funext x;simp [tax,Pinned,rank]
  rw [← e]
  exact count s (List.nil_subset _) List.nodup_nil base

theorem compare (a : ∀ x, card (route x p)≤card (route x q)) : visits p≤visits q := by
  have e (xs : List Bits) :
      (xs.map (fun x => (2:Nat)^card (route x p))).sum≤
      (xs.map (fun x => (2:Nat)^card (route x q))).sum := by
    induction xs with
    | nil => exact Nat.le_refl _
    | cons x xs ih =>
      simp only [List.map_cons,List.sum_cons]
      exact Nat.add_le_add (Nat.pow_le_pow_right (by decide) (a x)) ih
  have g := e (worlds (queries p ++ queries q))
  rw [countLaw (List.subset_append_left ..),countLaw (List.subset_append_right ..)] at g
  exact Nat.le_of_mul_le_mul_left g (Nat.two_pow_pos _)

#print axioms compare
end LeafCount
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
