import GuardBound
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
namespace Guarded
open Sharp SupportGap Triples.Rewards LeafCount
variable {us : List Nat} {p q : Plan} {n k d : Nat} {g : Energy}

variable {m t : Nat}

theorem sound (a : Computes f p) (w : Agrees t m f) (c : m &&& 4294967295=m)
    (h : Active m us) (s : us⊆List.range 5) (b : min (depth p) us.length≤d) :
    score t d m≤leaves p := by
  induction p generalizing f m us d with
  | leaf =>
    have e := one w a
    cases d <;> simp [score,e,leaves]
  | ask i l r u v =>
    rw [leaves]
    rw [depth] at b
    by_cases e : i∈us
    · obtain ⟨d,rfl⟩ := Nat.exists_eq_succ_of_ne_zero (n:=d) (by
        have := List.length_pos_of_mem e;omega)
      have z := List.length_erase_of_mem e
      have y : us.erase i⊆List.range 5 := (List.erase_subset ..).trans s
      exact Nat.le_trans (optionBound _ _ _ _ (List.mem_range.mp (s e)))
        (Nat.add_le_add (u a.1 (agreeChild w c _ _) (nextRow c _ _) (activeChild h c _ _)
          y (by omega)) (v a.2 (agreeChild w c _ _) (nextRow c _ _) (activeChild h c _ _)
          y (by omega)))
    obtain ⟨z,g⟩ := h i e
    cases z
    · have y := u a.1 (skip w i g) c h s (d:=d) (by omega)
      omega
    have y := v a.2 (skip w i g) c h s (d:=d) (by omega)
    omega

theorem fullActive : Active 4294967295 (List.range 5) := by
  intro i h
  refine ⟨false,fun x _ => ?_⟩
  simp only [List.mem_range] at h
  obtain ⟨j,rfl⟩ := Nat.exists_eq_add_of_le (show 5≤i by omega)
  rw [Nat.add_comm,sample,column,Nat.zero_testBit] <;> omega

theorem lower (a : Computes f p) (w : Agrees truth 4294967295 f) :
    11≤leaves p ∧ (depth p≤4 → 12≤leaves p) := by
  constructor
  · rw [← depthFive]
    exact sound a w (Nat.and_self _) fullActive (List.Subset.refl _) (by simp;omega)
  intro b
  rw [← depthFour]
  exact sound a w (Nat.and_self _) fullActive (List.Subset.refl _) (by omega)

#print axioms lower
end Guarded
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
