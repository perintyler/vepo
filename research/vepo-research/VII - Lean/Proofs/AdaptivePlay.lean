import AdaptivePlan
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

def play (t : Word) (ss : List Site) : Plan → Bits
  | .leaf => CutModel.witness (network t ss)
  | .ask i l h =>
    let x := setAt (play t (branchAt ss i false) l) i false
    let y := setAt (play t (branchAt ss i true) h) i true
    if energy t ss x≤energy t ss y then x else y

theorem join (f : Energy) (i : Nat) (x y : Bits)
    (a : Best (fix i false f) x) (b : Best (fix i true f) y) :
    let l := setAt x i false
    let r := setAt y i true
    Best f (if f l≤f r then l else r) := by
  intro l r z
  have p := a z
  have q := b z
  unfold fix at p q
  have d := setSelf z i
  dsimp only [l,r]
  cases e : z i
  · rw [e] at d
    rw [d] at p
    split <;> omega
  rw [e] at d
  rw [d] at q
  split <;> omega

theorem playLaw {p : Plan} (a : evaluate t ss p=true) :
    Best (energy t ss) (play t ss p) := by
  induction p generalizing ss with
  | leaf => exact pickLaw a
  | ask i l h u v =>
    rw [evaluate,Bool.and_eq_true] at a
    have q := u a.1
    have r := v a.2
    rw [branchLaw] at q r
    exact join _ _ _ _ q r

#print axioms playLaw
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
