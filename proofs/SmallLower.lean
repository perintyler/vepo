import SmallScore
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
namespace SmallConflict
open Sharp SupportGap Triples.Rewards LeafCount Guarded
variable {us : List Nat} {p q : Plan} {n k d : Nat} {g : Energy}

theorem lowerScore (s : Supported vs f) (h : Valid f p) (b : depth p≤d) :
    test d vs f≤leaves p := by
  induction p generalizing vs f d with
  | leaf => rw [trivialScore s h,leaves];decide
  | ask i l r u w =>
    rw [depth] at b
    rw [leaves]
    by_cases m : i∈vs
    · cases d with
      | zero => omega
      | succ d =>
        have y := u (fewer s i false) h.1 (d:=d) (by omega)
        have z := w (fewer s i true) h.2 (d:=d) (by omega)
        rw [test,combine]
        split
        · have := nodes l;omega
        have g : ∀ (ns : List Nat) (t : Nat), t∈ns → ns.foldr min 33≤t := by
          intro ns t a
          induction ns with
          | nil => contradiction
          | cons x xs ih =>
            rw [List.foldr_cons]
            rcases List.mem_cons.mp a with rfl|q
            · exact Nat.min_le_left ..
            exact Nat.le_trans (Nat.min_le_right ..) (ih q)
        exact Nat.le_trans (g _ _ (List.mem_map.mpr ⟨_,m,rfl⟩)) (Nat.add_le_add y z)
    have e : fix i false f=f := by
      funext x
      exact s _ _ (fun k b => by simp [setAt,show k≠i by rintro rfl;contradiction])
    have y := h.1
    rw [e] at y
    exact Nat.le_trans (u s y (by omega)) (Nat.le_add_right ..)

#print axioms lowerScore
end SmallConflict
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
