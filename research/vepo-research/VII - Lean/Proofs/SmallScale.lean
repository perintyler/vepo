import SmallFrontier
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

def twice (c : Int) (f : Energy) : Energy := fun x => c+2*f x

theorem twiceMixed (c : Int) (f : Energy) (i j : Nat) (x : Bits) :
    mixed (twice c f) i j x=2*mixed f i j x := by
  simp only [mixed,twice]
  omega

theorem twiceReady (a : Supported vs f) (c : Int) :
    Ready (twice c f) ↔ Ready f := by
  have s : Supported vs (twice c f) :=
    fun x y e => by simp [twice,a x y e]
  have u : Static vs (twice c f) ↔ Static vs f := by
    simp only [Static,twiceMixed]
    constructor
    · intro h i m j n x
      have := h i m j n x
      omega
    intro h i m j n x
    rw [h i m j n x]
  have z : required vs (twice c f)=required vs f := by
    funext i j b
    apply propext
    simp only [required,twiceMixed]
    refine and_congr_right fun _ => and_congr_right fun _ => exists_congr fun x => ?_
    simp only [show (0:Int)<2*mixed f i j x ↔ 0<mixed f i j x by omega]
    exact and_congr (by omega) (Iff.rfl)
  rw [readyIff s,readyIff a,u,z]

theorem twiceValid (a : Supported vs f) (c : Int) (p : Plan) :
    Valid (twice c f) p ↔ Valid f p := by
  induction p generalizing f with
  | leaf => exact twiceReady a c
  | ask i l r g h =>
    exact and_congr (g (fixedSupport a i false)) (h (fixedSupport a i true))

theorem twiceBudget (a : Supported vs f) (c : Int) (d k : Nat) :
    Budget (twice c f) d k ↔ Budget f d k := by
  simp only [Budget,twiceValid a c]

#print axioms twiceBudget
end SmallConflict
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
