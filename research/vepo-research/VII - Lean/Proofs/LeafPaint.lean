import LeafOrder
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

def paint : Plan → Nat → Nat → Plan
  | .leaf, _, _ => .leaf
  | .ask _ l r, k, n =>
    let a := min (n-1) (size l)
    let b := min (n-1) (size r)
    .ask k (paint l (k+1) a) (paint r (k+n-b) b)

theorem shapeLaw (p : Plan) (k n : Nat) :
    depth (paint p k n)=depth p ∧ leaves (paint p k n)=leaves p := by
  induction p generalizing k n with
  | leaf => exact ⟨rfl,rfl⟩
  | ask i l r a b =>
    simp only [paint,depth,leaves,(a _ _).1,(b _ _).1,(a _ _).2,(b _ _).2,and_self]

theorem room (p : Plan) : depth p≤size p := by
  induction p with
  | leaf => exact Nat.le_refl _
  | ask i l r a b => rw [depth,fork];omega

theorem painted (h : depth p≤n) (u : n≤size p) (k : Nat) :
    Fresh (paint p k n) ∧ ∀ j, j∈queries (paint p k n) ↔ k≤j ∧ j<k+n := by
  induction p generalizing k n with
  | leaf =>
    have z : n=0 := Nat.eq_zero_of_le_zero u
    simp [paint,Fresh,queries,z]
  | ask i l r a b =>
    rw [depth] at h
    rw [fork] at u
    have := room l
    have := room r
    obtain ⟨c,g⟩ := a (n:=min (n-1) (size l)) (by omega) (by omega) (k+1)
    obtain ⟨w,e⟩ := b (n:=min (n-1) (size r)) (by omega) (by omega)
      (k+n-min (n-1) (size r))
    simp only [paint,Fresh,queries,List.mem_cons,List.mem_append,g,e,c,w,and_true]
    refine ⟨by omega,fun j => ?_⟩
    omega

#print axioms painted
end LeafCount
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
