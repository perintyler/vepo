import SmallScale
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

def sampleClauses : Formula :=
  [[(1, true)],
   [(3, true)],
   [(4, true)],
   [(2, true)],
   [(1, false), (4, true)],
   [(1, true), (3, false)],
   [(0, false), (2, false)],
   [(0, false), (4, false)],
   [(0, false), (3, false), (5, false)],
   [(3, true), (4, false), (5, true)],
   [(0, false), (4, false), (5, false)],
   [(1, false), (3, false), (5, true)],
   [(1, false), (2, false), (5, true)],
   [(2, true), (4, false), (5, false)],
   [(1, true), (2, false), (3, true), (5, true)],
   [(0, true), (1, true), (3, false), (4, false), (5, true)],
   [(0, true), (2, false), (3, false), (4, true), (5, true)]]

def fileSix := file sampleClauses []
def goalSix := target sampleClauses.length

theorem dimensions (x : Bits) :
    goalSix.length=34 ∧ (render fileSix x).length=61 := by
  rw [goalSix,targetLength,fileSix,Alternating.fixed]
  exact ⟨by decide,rfl⟩

theorem used : fileSix.map Site.i⊆[0,1,2,3,4,5] := by
  intro i m
  have h : ((fileSix.map Site.i).all fun j => decide (j∈[0,1,2,3,4,5]))=true := by
    decide +kernel
  exact of_decide_eq_true (List.all_eq_true.mp h i m)

theorem prices :
    ((worlds [0,1,2,3,4,5]).all fun x =>
      decide ((loss x sampleClauses : Int)=4+six x))=true := by decide +kernel

theorem fileLaw : energy goalSix fileSix=twice 35 six := by
  funext x
  obtain ⟨v,m,h⟩ := coversPins [0,1,2,3,4,5] x
  have a := of_decide_eq_true (List.all_eq_true.mp prices v m)
  rw [energySupport goalSix fileSix x v (fun i b => h i (used b)),twice,sixSupport x v h,
    goalSix,fileSix,charge,show bias sampleClauses=27 by decide,
    show Alternating.count v []=0 by rfl]
  omega

#print axioms fileLaw
end SmallConflict
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
