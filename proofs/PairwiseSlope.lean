import UnaryGap
import CutOptimizer
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

def Static (vs : List Nat) (f : Energy) :=
  ∀ i∈vs, ∀ j∈vs, ∀ x, mixed f i j x=mixed f i j base

theorem gradient (f : Energy) (i j : Nat) (x : Bits) :
    marginal (marginal f i) j x=mixed f i j x := by
  change (f (corner i j true true x)-f (corner i j false true x))-
    (f (corner i j true false x)-f (corner i j false false x))=_
  unfold mixed
  omega

theorem supported (s : Supported vs f) (i : Nat) : Supported vs (marginal f i) := by
  intro x y h
  have e (b : Bool) : f (setAt x i b)=f (setAt y i b) :=
    s _ _ (fun k m => by simp [setAt,h k m])
  rw [marginal,marginal,e,e]

theorem flat (h : Static vs f) (m : i∈vs) : Flat vs (marginal f i) := by
  intro j q k _ x
  rw [← gradient,marginal]
  simp only [gradient,h i m j q]
  omega

theorem formula (s : Supported vs f) (h : Static vs f) (m : i∈vs)
    (us : List Nat) (p : us⊆vs) (n : us.Nodup) (x : Bits) :
    marginal f i (project us x)=weight f i+lin (fun j => mixed f i j base) us x := by
  rw [linearize (supported s i) (flat h m) x us p n]
  rw [show weight (marginal f i)=(fun j => mixed f i j base) from funext (fun j => gradient f i j base)]
  rfl

#print axioms formula
end PairwiseCost
end Residual
end Alignment
end CutModel
