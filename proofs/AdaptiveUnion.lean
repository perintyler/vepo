import AdaptiveFixed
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

variable {us : List Nat} {p : Plan} {n : Nat}

def queries : Plan → SetList
  | .leaf => []
  | .ask i l r => i::(queries l++queries r)

def leaves : Plan → Nat
  | .leaf => 1
  | .ask _ l r => leaves l + leaves r

theorem nodes (p : Plan) : (queries p).length+1=leaves p := by
  induction p with
  | leaf => rfl
  | ask i l r a b =>
    rw [queries,leaves,List.length_cons,List.length_append]
    omega

theorem capacity (p : Plan) : leaves p ≤ 2^depth p := by
  induction p with
  | leaf => exact Nat.le_refl _
  | ask i l r a b =>
    rw [leaves,depth,Nat.pow_succ]
    have := Nat.pow_le_pow_right (n := 2) (by decide) (Nat.le_max_left (depth l) (depth r))
    have := Nat.pow_le_pow_right (n := 2) (by decide) (Nat.le_max_right (depth l) (depth r))
    omega

theorem allowedLaw (p : Plan) : allowed us p ↔ queries p⊆us := by
  induction p with
  | leaf => simp [allowed,queries]
  | ask i l r a b => rw [allowed,queries,List.cons_subset,List.append_subset,a,b]

theorem unionBound (a : Valid f p) (m : allowed us p) :
    Fixed f us (leaves p - 1) := by
  have h := exhaustion a ((allowedLaw _).mpr (List.Subset.refl _))
  exact clean ((allowedLaw _).mp m) h (by have := nodes p;omega)

theorem exponential (h : Within f us n) : Fixed f us (2^n-1) := by
  obtain ⟨p,m,a,b⟩ := (withinLaw ..).mp h
  obtain ⟨D,q,d,g,e⟩ := unionBound a m
  have := Nat.le_trans (capacity p) (Nat.pow_le_pow_right (by decide) b)
  exact ⟨D,q,d,by omega,e⟩

#print axioms exponential
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
