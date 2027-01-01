import GuardToll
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

variable {gs : List Nat} {c : Int}

def layer (f : Energy) (gs : List Nat) : Energy := fun x => f x*toll (edges gs) x
def wrapped (c : Int) (f : Energy) (gs : List Nat) : Energy := fun x => c+2*layer f gs x

theorem mixedLayer (s : Supported vs f) (a : i∉vs) (b : j∉vs) (x : Bits) :
    mixed (wrapped c f gs) i j x=2*f x*mixed (toll (edges gs)) i j x := by
  have e (u w : Bool) : f (corner i j u w x)=f x :=
    s _ _ fun k m => by
      have h : k≠i := by rintro rfl;contradiction
      have q : k≠j := by rintro rfl;contradiction
      simp [corner,h,q]
  simp only [mixed,wrapped,layer,e,Int.mul_sub,Int.mul_add,Int.mul_assoc]
  omega

theorem invariantMixed (a : Pairwise f) (i j : Nat) (x : Bits) :
    mixed f i j x=mixed f i j base := by
  obtain ⟨fs,rfl⟩ := a
  exact staticPrice fs [i,j] i (by simp) j (by simp) x

theorem detect (s : Supported vs f) (g : ∀ u∈gs, u∉vs)
    (p : Pairwise (residual (wrapped c f gs) D v))
    (a : i∈gs) (b : j∈gs) (e : i≠j) (l : i∉D) (r : j∉D) :
    Flat (residual f D v) := by
  have h := (easyToll (edges gs)).1
  have u := (fee e (edges gs) base).2 (edgeLaw.mpr ⟨a,b⟩)
  intro x y
  have q := (invariantMixed p i j x).trans (invariantMixed p i j y).symm
  rw [intact l r,intact l r,mixedLayer s (g i a) (g j b),mixedLayer s (g i a) (g j b),
    invariantMixed h i j _, invariantMixed h i j (force D v y)] at q
  have z := Int.eq_of_mul_eq_mul_right (by omega : mixed (toll (edges gs)) i j base≠0) q
  unfold residual
  omega

theorem release (h : ∀ x, 0≤f x) (a : Flat (residual f D v)) (gs : List Nat) (c : Int) :
    Ready (residual (wrapped c f gs) D v) := by
  have e : residual (wrapped c f gs) D v=residual
      (fun x => c+2*(residual f D v base*toll (edges gs) x)) D v := by
    funext x
    have z := a x base
    simp only [residual,wrapped,layer] at z ⊢
    rw [z]
  rw [e]
  exact closed (Sharp.ready (Sharp.plus (constant _) (easyTimes
    (easyTimes (easyToll _) _ (h _)) _ (by decide)))) _ _

#print axioms detect
end Guarded
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
