import RewardSize
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

namespace Triples
variable {k n : Nat} {us : List Nat} {g : Energy}

variable {es : Graph} {A B e : SetList}

namespace Rewards
open Adaptive
variable {ls : SetList} {c : Int}

def LitUp (e : SetList) (D : SetList) (v : Bits) := ∀ i∈e, i∈D → v i=true

theorem agree (a : ∀ i∈e, x i=y i) : miss e x=miss e y := by
  have h : e.all x=e.all y := by
    apply Bool.eq_iff_iff.mpr
    simp only [List.all_eq_true]
    exact ⟨fun p i m => (a i m).symm.trans (p i m),fun p i m => (a i m).trans (p i m)⟩
  simp [miss,h]

theorem outsideLeft (p : i∉e) (x : Bits) : mixed (miss e) i j x=0 := by
  have h (b : Bool) : miss e (corner i j false b x)=miss e (corner i j true b x) :=
    agree (fun k m => by simp [corner,show k≠i by rintro rfl;contradiction])
  rw [mixed,h,h]
  omega

theorem outsideRight (p : j∉e) (x : Bits) : mixed (miss e) i j x=0 := by
  have h (b : Bool) : miss e (corner i j b false x)=miss e (corner i j b true x) :=
    agree (fun k m => by simp [corner,show k≠j by rintro rfl;contradiction])
  rw [mixed,h,h]
  omega

theorem unlit (m : i∈e) (h : x i=false) : miss e x=2 := by
  rw [miss]
  split
  · rename_i q
    have := List.all_eq_true.mp q i m
    simp_all
  rfl

theorem inside (a : i∈e) (b : j∈e) (p : i≠j) (x : Bits) :
    mixed (miss e) i j x=miss e (corner i j true true x)-2 := by
  rw [mixed,unlit a (by simp [corner]),unlit (x:=corner i j false true x) a (by simp [corner]),
    unlit (x:=corner i j true false x) b (by simp [corner,Ne.symm p])]
  omega

#print axioms inside
end Rewards
end Triples
end PairwiseCost
end Residual
end Alignment
end CutModel
