import GuardActive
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

theorem optionBound (t d m i : Nat) (h : i<5) :
    score t (d+1) m≤score t d (rows m i false)+score t d (rows m i true) := by
  rw [score]
  split
  · have pos (x : Nat) : 1≤score t d x := by
      induction d generalizing x with
      | zero => rw [score];split <;> decide
      | succ d ih =>
        rw [score];split
        · decide
        dsimp
        simp only [Nat.le_min]
        repeat' first | constructor | exact Nat.le_trans (ih _) (Nat.le_add_right ..)
    exact Nat.le_trans (pos _) (Nat.le_add_right ..)
  have : i=0 ∨ i=1 ∨ i=2 ∨ i=3 ∨ i=4 := by omega
  rcases this with rfl|rfl|rfl|rfl|rfl <;> dsimp <;> omega

theorem skip (a : Agrees t m f) (i : Nat) {b : Bool}
    (z : ∀ x, m.testBit x=true → sample x i=b) :
    Agrees t m (fix i b f) := by
  intro x h
  rw [fix,← z x h,setSelf]
  exact a x h

#print axioms optionBound
end Guarded
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
